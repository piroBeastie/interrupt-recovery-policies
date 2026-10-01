"""
summarize.py - tables from a results JSONL.

Prints, for each model file given:
  Table 1  pass rate by policy x interruption type, scored on the EFFECTIVE response
  Table 2  the same, scored on the LAST TURN only  (the gap is the headline result)
  Table 3  user-visible cost: retracted words, regenerated tokens, wall clock
  Table 4  failure-mode breakdown per policy
  Table 5  duplication for the continue family (items delivered vs items asked for)

Every table can be restricted to tasks whose uninterrupted base response passed
(--base-pass), which is the comparison PROJECT_RULES.md asks to report alongside the overall one.

Pass rates carry percentile-bootstrap 95% CIs, resampled over tasks rather than rows so
that the six policies sharing a task are not treated as independent observations.
"""
import argparse
import json
import random
from collections import Counter, defaultdict

KIND_ORDER = ["additive", "revision", "retraction"]


def _order():
    # Imported lazily so this module stays importable on its own.
    from .policies import CANONICAL_ORDER
    return CANONICAL_ORDER


POLICY_ORDER = ["continue-turn", "continue-inline", "continue-instructed", "rewind-line",
                "rewind-half", "restart-merged", "restart-with-trace"]
CONTINUE_FAMILY = {"continue-turn", "continue-inline", "continue-instructed"}


def load(paths):
    """
    Read result rows and normalise policy labels on the way in.

    Results are append-only, so rows written before the "continue" -> "continue-turn"
    rename keep their original label on disk; the canonical name is applied here.
    """
    from .policies import canon
    rows = []
    for p in paths:
        with open(p, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    r = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if "policy" in r:
                    r["policy"] = canon(r["policy"])
                rows.append(r)
    return rows


def token_cost(r):
    """Real compute cost: tokens generated plus tokens the prompt carried (reviewer item 1)."""
    return r.get("regen_tokens", 0) + r.get("prompt_tokens", 0)


def retracted_fraction(r):
    shown = r.get("shown_words") or 0
    if shown <= 0:
        return None
    return r.get("retracted_words", 0) / shown


def _quantiles(xs):
    if not xs:
        return (float("nan"),) * 5
    s = sorted(xs)

    def q(p):
        if len(s) == 1:
            return s[0]
        i = p * (len(s) - 1)
        lo, hi = int(i), min(len(s) - 1, int(i) + 1)
        return s[lo] + (s[hi] - s[lo]) * (i - lo)

    return s[0], q(0.25), q(0.5), q(0.75), s[-1]


def bootstrap_ci(values_by_task, n=2000, seed=0, alpha=0.05):
    """
    Percentile bootstrap over TASKS. values_by_task maps task_id -> list of 0/1 outcomes.
    Resampling whole tasks keeps the clustered structure of the design.
    """
    keys = list(values_by_task)
    if not keys:
        return (float("nan"), float("nan"))
    rng = random.Random(seed)
    means = []
    for _ in range(n):
        tot = cnt = 0
        for _ in range(len(keys)):
            for v in values_by_task[keys[rng.randrange(len(keys))]]:
                tot += v
                cnt += 1
        if cnt:
            means.append(tot / cnt)
    if not means:
        return (float("nan"), float("nan"))
    means.sort()
    lo = means[int((alpha / 2) * len(means))]
    hi = means[min(len(means) - 1, int((1 - alpha / 2) * len(means)))]
    return lo, hi


def _rate(rows, field):
    if not rows:
        return float("nan"), 0
    ok = sum(1 for r in rows if r.get(field))
    return ok / len(rows), len(rows)


def _cell(rows, field, ci, seed):
    rate, n = _rate(rows, field)
    if n == 0:
        return "    -     "
    if not ci:
        return "{:5.1f}% ({:3d})".format(100 * rate, n)
    by_task = defaultdict(list)
    for r in rows:
        by_task[r["task_id"]].append(1 if r.get(field) else 0)
    lo, hi = bootstrap_ci(by_task, seed=seed)
    return "{:5.1f}% [{:4.1f},{:4.1f}]".format(100 * rate, 100 * lo, 100 * hi)


def table_pass(rows, field, title, ci, seed):
    print()
    print(title)
    interrupted = [r for r in rows if r["kind"] in KIND_ORDER]
    kinds = [k for k in KIND_ORDER if any(r["kind"] == k for r in interrupted)]
    policies = [p for p in POLICY_ORDER if any(r["policy"] == p for r in interrupted)]
    w = 22 if ci else 14
    print("  {:<20}".format("policy") + "".join("{:>{w}}".format(k, w=w) for k in kinds)
          + "{:>{w}}".format("ALL", w=w))
    for p in policies:
        line = "  {:<20}".format(p)
        for k in kinds:
            sub = [r for r in interrupted if r["policy"] == p and r["kind"] == k]
            line += "{:>{w}}".format(_cell(sub, field, ci, seed), w=w)
        sub = [r for r in interrupted if r["policy"] == p]
        line += "{:>{w}}".format(_cell(sub, field, ci, seed), w=w)
        print(line)


def table_cost(rows):
    """
    Regeneration cost is measured in model tokens from Ollama's eval_count and
    prompt_eval_count, not in words (reviewer item 1). Retraction stays in words because
    it measures text a human saw and lost, and the cut points are defined the same way.
    """
    print()
    print("TABLE 3 - cost per interrupted generation (means; tokens from Ollama counters)")
    print("  {:<20}{:>13}{:>12}{:>13}{:>13}{:>10}".format(
        "policy", "retracted_w", "eval_tok", "prompt_tok", "total_tok", "wall_s"))
    interrupted = [r for r in rows if r["kind"] in KIND_ORDER]
    for p in POLICY_ORDER:
        sub = [r for r in interrupted if r["policy"] == p]
        if not sub:
            continue
        n = len(sub)
        print("  {:<20}{:>13.1f}{:>12.1f}{:>13.1f}{:>13.1f}{:>10.2f}".format(
            p,
            sum(r.get("retracted_words", 0) for r in sub) / n,
            sum(r.get("regen_tokens", 0) for r in sub) / n,
            sum(r.get("prompt_tokens", 0) for r in sub) / n,
            sum(token_cost(r) for r in sub) / n,
            sum(r.get("wall_s", 0) for r in sub) / n))


def table_token_cost(rows, tasks_path="tasks.jsonl"):
    """
    Reviewer item 7: compute cost from deterministic GGUF tokenisation, under both
    no-cache and KV-reuse accounting. Ollama's prompt_eval_count is not used - it nets out
    whatever the server's prefix cache happened to hold, so the same prompt can report
    different counts depending only on what ran before it.
    """
    from .policies import build, model_family
    from .tokens import cost, default_system, render_chat

    interrupted = [r for r in rows if r["kind"] in KIND_ORDER]
    if not interrupted:
        return
    model = interrupted[0].get("model")
    try:
        fam = model_family(model)
        sysp = default_system(model)
    except Exception as e:
        print()
        print("TABLE 9 - token cost unavailable: {}".format(e))
        return

    tasks = {}
    with open(tasks_path, "r", encoding="utf-8") as f:
        for line in f:
            t = json.loads(line)
            tasks[t["task_id"]] = t

    agg = defaultdict(lambda: [0, 0, 0, 0])
    for r in interrupted:
        t = tasks.get(r["task_id"])
        if t is None:
            continue
        it = t["interruptions"][r["kind"]]
        # Rows carry the canonical policy name; build() wants the implementation name.
        pol = r["policy"]
        try:
            pr = build("continue" if pol == "continue-turn" else pol,
                       t, it, r.get("partial") or "", model=model)
        except ValueError:
            continue
        text = (pr.raw_prompt if pr.raw_prompt is not None
                else render_chat(fam, pr.messages, system=sysp))
        nc, kv = cost(model, fam, text, t["prompt"], r.get("partial") or "")
        a = agg[pol]
        a[0] += nc
        a[1] += kv
        a[2] += r.get("regen_tokens", 0)
        a[3] += 1

    print()
    print("TABLE 9 - compute cost, deterministic GGUF tokenisation (means per generation)")
    print("  no-cache = every prompt token; KV-reuse = only tokens not already cached")
    print("  {:<20}{:>11}{:>11}{:>10}{:>13}{:>13}".format(
        "policy", "prompt_nc", "prompt_kv", "gen", "TOTAL_nc", "TOTAL_kv"))
    for p in POLICY_ORDER:
        if p not in agg:
            continue
        nc, kv, g, n = agg[p]
        print("  {:<20}{:>11.1f}{:>11.1f}{:>10.1f}{:>13.1f}{:>13.1f}".format(
            p, nc / n, kv / n, g / n, (nc + g) / n, (kv + g) / n))


def _relaxed_item_count(text):
    """
    Marker-agnostic item count: every non-empty line is an item, markers or not.

    Deliberately the most permissive reading a human might take, so the resulting figure is
    an UPPER bound on how much of the failure rate is an artefact of marker formatting
    rather than of the recovery policy. Lines ending in ':' are treated as preamble
    ("Here are the reasons:") and not counted.
    """
    n = 0
    for ln in (text or "").split("\n"):
        s = ln.strip()
        if not s or s.endswith(":"):
            continue
        n += 1
    return n


def table_marker_sensitivity(rows, tasks_path="tasks.jsonl"):
    """
    Reviewer item 2: how many failures are MARKER-ONLY - they would pass if bullet markers
    were ignored - broken down by policy and cut.

    If that share is large, or uneven across policies, the headline pass rates are partly
    measuring whether the model emitted "- " and a referee will say so.
    """
    from .verifiers import check, describe

    tasks = {}
    with open(tasks_path, "r", encoding="utf-8") as f:
        for line in f:
            t = json.loads(line)
            tasks[t["task_id"]] = t

    interrupted = [r for r in rows if r["kind"] in KIND_ORDER]
    stats = defaultdict(lambda: [0, 0])      # (policy, cut) -> [marker_only, failures]
    by_policy = defaultdict(lambda: [0, 0])

    for r in interrupted:
        if r.get("passed"):
            continue
        t = tasks.get(r["task_id"])
        if t is None:
            continue
        active = t["interruptions"][r["kind"]]["active"]
        text = r.get("effective") or ""

        counts = [c for c in active if c["type"] == "item_count"]
        others = [c for c in active if c["type"] != "item_count"]
        # Marker-only means: everything except the item count already holds, the item count
        # fails as written, and it would hold if unmarked lines counted as items.
        marker_only = (
            bool(counts)
            and all(check(text, c) for c in others)
            and not all(check(text, c) for c in counts)
            and all(_relaxed_item_count(text) == int(c["n"]) for c in counts)
        )
        stats[(r["policy"], r["cut"])][1] += 1
        by_policy[r["policy"]][1] += 1
        if marker_only:
            stats[(r["policy"], r["cut"])][0] += 1
            by_policy[r["policy"]][0] += 1

    print()
    print("TABLE 10 - marker-only failures (would PASS if bullet markers were ignored)")
    print("  upper bound: every non-empty line counted as an item")
    cuts = sorted({c for (_, c) in stats})
    print("  {:<20}".format("policy") + "".join("{:>14}".format("cut " + str(c))
                                                for c in cuts) + "{:>16}".format("ALL"))
    for p in POLICY_ORDER:
        if p not in by_policy:
            continue
        line = "  {:<20}".format(p)
        for c in cuts:
            mo, n = stats[(p, c)]
            line += "{:>14}".format("{}/{} {:.0f}%".format(mo, n, 100 * mo / n) if n else "-")
        mo, n = by_policy[p]
        line += "{:>16}".format("{}/{} {:.0f}%".format(mo, n, 100 * mo / n) if n else "-")
        print(line)
    tot_mo = sum(v[0] for v in by_policy.values())
    tot_n = sum(v[1] for v in by_policy.values())
    if tot_n:
        print()
        print("  overall: {}/{} failures ({:.1f}%) are marker-only".format(
            tot_mo, tot_n, 100 * tot_mo / tot_n))
        spread = [100 * v[0] / v[1] for v in by_policy.values() if v[1]]
        print("  spread across policies: {:.1f}% to {:.1f}%  <- uneven means the headline"
              .format(min(spread), max(spread)))
        print("  ordering is partly a formatting artefact")


def table_ceiling(rows, seed=0):
    """
    Reviewer item 4: restart-merged is the reference ceiling and every policy is reported
    as gap-to-ceiling paired with its retraction cost, under both accounting rules.
    """
    from .policies import CEILING_POLICY
    interrupted = [r for r in rows if r["kind"] in KIND_ORDER]
    ref = [r for r in interrupted if r["policy"] == CEILING_POLICY]
    if not ref:
        print()
        print("TABLE 7 - gap-to-ceiling: reference policy {} absent".format(CEILING_POLICY))
        return
    ceil_eff, _ = _rate(ref, "passed")
    ceil_lt, _ = _rate(ref, "lt_passed")

    print()
    print("TABLE 7 - {} GAP-TO-CEILING = effective(ceiling) - effective(p)".format(SYM_CEIL))
    print("  ceiling = {} ({:.1f}% effective). POSITIVE => this far BELOW the ceiling."
          .format(CEILING_POLICY, 100 * ceil_eff))
    print("  {} is shown alongside for contrast; the two are different quantities."
          .format(SYM_ACC))
    print("  {:<20}{:>24}{:>10}{:>10}{:>13}".format(
        "policy", "effective [95% CI]", SYM_CEIL, SYM_ACC, "retracted_w"))
    for p in POLICY_ORDER:
        sub = [r for r in interrupted if r["policy"] == p]
        if not sub:
            continue
        e, _ = _rate(sub, "passed")
        l, _ = _rate(sub, "lt_passed")
        by_task = defaultdict(list)
        for r in sub:
            by_task[r["task_id"]].append(1 if r.get("passed") else 0)
        lo, hi = bootstrap_ci(by_task, seed=seed)
        print("  {:<20}{:>11.1f}% [{:4.1f},{:4.1f}]{:>+10.1f}{:>+10.1f}{:>13.1f}".format(
            p, 100 * e, 100 * lo, 100 * hi,
            100 * (ceil_eff - e),   # D_ceil: positive = below the ceiling
            100 * (l - e),          # D_acc:  positive = flattered by last-turn scoring
            sum(r.get("retracted_words", 0) for r in sub) / len(sub)))
    print()
    print("  NOTE: the restart pair is reported as statistically indistinguishable and")
    print("  jointly the ceiling. They are never ranked against each other - the ordering")
    print("  reverses between the base-pass-restricted and full sets.")


def table_retracted_fraction(rows):
    """
    Reviewer item 2 / H2: policy names imply a retraction fraction; this reports what
    actually happened, per policy x cut. Quartiles rather than a mean, because the claim
    under test is about dispersion at early cuts.
    """
    print()
    print("TABLE 8 - realized retracted fraction per policy x cut  (of text already shown)")
    print("  a name like 'rewind-half' implies 0.50; these are the fractions observed.")
    print("  {:<20}{:>6}{:>9}{:>8}{:>8}{:>8}{:>8}{:>8}".format(
        "policy", "cut", "n", "min", "p25", "median", "p75", "max"))
    interrupted = [r for r in rows if r["kind"] in KIND_ORDER]
    cuts = sorted({r["cut"] for r in interrupted})
    for p in POLICY_ORDER:
        if p.startswith("restart"):
            continue  # always retracts everything by construction
        for c in cuts:
            fr = [retracted_fraction(r) for r in interrupted
                  if r["policy"] == p and r["cut"] == c]
            fr = [f for f in fr if f is not None]
            if not fr:
                continue
            mn, q1, md, q3, mx = _quantiles(fr)
            print("  {:<20}{:>6.2f}{:>9}{:>8.2f}{:>8.2f}{:>8.2f}{:>8.2f}{:>8.2f}".format(
                p, c, len(fr), mn, q1, md, q3, mx))


def table_failures(rows):
    print()
    print("TABLE 4 - failure modes on the effective response (counts)")
    print("  {:<20}{:>8}{:>10}{:>14}{:>8}{:>8}".format(
        "policy", "pass", "inertia", "displacement", "both", "n"))
    interrupted = [r for r in rows if r["kind"] in KIND_ORDER]
    for p in POLICY_ORDER:
        sub = [r for r in interrupted if r["policy"] == p]
        if not sub:
            continue
        c = Counter(r["label"] for r in sub)
        print("  {:<20}{:>8}{:>10}{:>14}{:>8}{:>8}".format(
            p, c["pass"], c["inertia"], c["displacement"], c["both"], len(sub)))


def table_duplication(rows):
    """
    The mechanism behind the effective/last-turn gap: after an interruption the model
    re-emits what it already wrote, so the user receives more items than they asked for.
    """
    print()
    print("TABLE 5 - duplication (effective response has MORE items than requested)")
    print("  {:<20}{:>12}{:>16}{:>16}".format(
        "policy", "dup_rate", "mean_excess", "mean_items"))
    interrupted = [r for r in rows
                   if r["kind"] in KIND_ORDER and r.get("expected_items")]
    for p in POLICY_ORDER:
        sub = [r for r in interrupted if r["policy"] == p]
        if not sub:
            continue
        dup = [r for r in sub if r["n_items"] > r["expected_items"]]
        excess = [r["n_items"] - r["expected_items"] for r in sub]
        print("  {:<20}{:>11.1f}%{:>16.2f}{:>16.2f}".format(
            p, 100 * len(dup) / len(sub),
            sum(excess) / len(sub),
            sum(r["n_items"] for r in sub) / len(sub)))


# Two quantities that must never share the name "gap" (reviewer ruling):
#
#   D_acc   ACCOUNTING GAP   = last-turn(p) - effective(p)      same policy, two rules
#           How much scoring only the last turn flatters a policy. Zero by construction
#           for the restart family, whose effective response IS its last turn.
#
#   D_ceil  GAP-TO-CEILING   = effective(ceiling) - effective(p)   two policies, one rule
#           How far below the ceiling a policy sits. Positive means worse than the ceiling.
#
# They answer different questions and have different zero points. Mixing them in the
# abstract is exactly the error this naming exists to prevent.
SYM_ACC = "D_acc"
SYM_CEIL = "D_ceil"


def table_gap(rows):
    print()
    print("HEADLINE - {} ACCOUNTING GAP = last-turn(p) - effective(p), same policy"
          .format(SYM_ACC))
    print("  positive => scoring only the last turn flatters this policy")
    print("  {:<20}{:>14}{:>14}{:>12}".format(
        "policy", "effective", "last-turn", SYM_ACC))
    interrupted = [r for r in rows if r["kind"] in KIND_ORDER]
    for p in POLICY_ORDER:
        sub = [r for r in interrupted if r["policy"] == p]
        if not sub:
            continue
        e, _ = _rate(sub, "passed")
        l, _ = _rate(sub, "lt_passed")
        print("  {:<20}{:>13.1f}%{:>13.1f}%{:>+11.1f}".format(
            p, 100 * e, 100 * l, 100 * (l - e)))


def summary_header(rows, label):
    base = [r for r in rows if r["kind"] == "base"]
    interrupted = [r for r in rows if r["kind"] in KIND_ORDER]
    models = sorted({r.get("model", "?") for r in rows})
    print("=" * 78)
    print("{}".format(label))
    print("=" * 78)
    print("  model(s)       : {}".format(", ".join(models)))
    if rows:
        r0 = rows[0]
        print("  ollama         : {}   quant: {}   seed: {}   num_predict: {}".format(
            r0.get("ollama_version"), r0.get("quantization"), r0.get("seed"),
            r0.get("num_predict")))
    print("  base rows      : {}  ({} passed uninterrupted = {:.1f}%)".format(
        len(base), sum(1 for r in base if r.get("passed")),
        100 * sum(1 for r in base if r.get("passed")) / max(1, len(base))))
    print("  interrupted    : {}".format(len(interrupted)))
    cuts = sorted({r["cut"] for r in interrupted})
    print("  cut points     : {}".format(", ".join(str(c) for c in cuts)))


def table_by_cut(rows):
    print()
    print("TABLE 6 - effective pass rate by cut point (does the best policy depend on depth?)")
    interrupted = [r for r in rows if r["kind"] in KIND_ORDER]
    cuts = sorted({r["cut"] for r in interrupted})
    print("  {:<20}".format("policy") + "".join("{:>12}".format(c) for c in cuts))
    for p in POLICY_ORDER:
        sub = [r for r in interrupted if r["policy"] == p]
        if not sub:
            continue
        line = "  {:<20}".format(p)
        for c in cuts:
            s = [r for r in sub if r["cut"] == c]
            rate, n = _rate(s, "passed")
            line += "{:>11.1f}%".format(100 * rate) if n else "{:>12}".format("-")
        print(line)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--base-pass", action="store_true",
                    help="restrict to tasks whose uninterrupted base response passed")
    ap.add_argument("--no-ci", dest="ci", action="store_false",
                    help="skip bootstrap CIs (faster; ranking claims are then unsupported)")
    ap.set_defaults(ci=True)  # reviewer item 5: CIs on by default, always
    ap.add_argument("--tokens", action="store_true",
                    help="Table 9: deterministic GGUF token cost (no-cache and KV-reuse)")
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args(argv)

    rows = load(a.files)
    if not rows:
        raise SystemExit("no rows found in: " + ", ".join(a.files))

    label = "ALL TASKS"
    if a.base_pass:
        rows = [r for r in rows if r.get("base_passed")]
        label = "TASKS WHOSE BASE RESPONSE PASSED"
        if not rows:
            raise SystemExit("no rows left after --base-pass filter")

    summary_header(rows, label)
    table_pass(rows, "passed",
               "TABLE 1 - pass rate on the EFFECTIVE response (everything the user received)",
               a.ci, a.seed)
    table_pass(rows, "lt_passed",
               "TABLE 2 - pass rate on the LAST TURN only (what an editable UI would score)",
               a.ci, a.seed)
    table_gap(rows)
    table_cost(rows)
    table_failures(rows)
    table_duplication(rows)
    table_by_cut(rows)
    table_ceiling(rows, a.seed)
    table_retracted_fraction(rows)
    table_marker_sensitivity(rows)
    if a.tokens:
        table_token_cost(rows)
    print()
    if not a.ci:
        print("  NOTE: CIs were skipped (--no-ci). Do not make ranking claims from this run.")
        print()


if __name__ == "__main__":
    main()
