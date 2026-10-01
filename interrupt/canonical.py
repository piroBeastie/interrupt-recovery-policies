"""
canonical.py - the single population every reported number must come from.

Written after a reviewer found four mutually inconsistent figures across the draft
(cut-point OR 0.59 vs 0.37, retraction OR 13.27 vs 9.51, D_ceil 57.6 vs 57.4, n 15,705 vs
13,554) and a 144-row hole where retraction bands were non-contiguous. The cause was
sections drawing on different populations: pre- and post-rescore, with and without the
continue-inline pass.

The canonical population is:
  * rescored files only (post verifier fix)
  * inline pass INCLUDED
  * base-pass restricted
  * interrupted rows only

Retraction bands are contiguous and exhaustive: f = 0, 0 < f < 0.95, f >= 0.95.

    python -m interrupt.canonical            # prints every figure the paper quotes
"""
import argparse
import io
import json
from collections import Counter, defaultdict

from .summarize import KIND_ORDER, load, retracted_fraction, token_cost
from .mechanism import POLICY_FAMILY, repeated_line_fraction
from .tasks import generate

MODELS = {
    "qwen2.5:7b": ["results/qwen2.5_7b-instruct-q4_K_M_rescored.jsonl",
                   "results/qwen2.5_7b-instruct-q4_K_M_inline_rescored.jsonl"],
    "llama3.1:8b": ["results/llama3.1_8b-instruct-q4_K_M_np600_rescored.jsonl",
                    "results/llama3.1_8b-instruct-q4_K_M_inline_rescored.jsonl"],
    # Small-model baseline. Same grid, same seed, same verifiers; rescoring it changed
    # 0 of 19,500 verdicts, confirming it ran under the post-fix language verifier.
    "qwen2.5:1.5b": ["results/qwen2.5_1.5b-instruct-q4_K_M_main_rescored.jsonl",
                     "results/qwen2.5_1.5b-instruct-q4_K_M_inline_rescored.jsonl"],
}
# The prose stratum (interrupt/prose.py). Separate because the rewind unit is a clause
# rather than a line, so the policies are not the same policies -- reported side by side with
# the list stratum, never pooled into it. All seven policies ran in one pass here, so unlike
# the main grid there is no separate inline file to merge.
PROSE_MODELS = {
    "qwen2.5:7b": ["results/prose_qwen2.5_7b-instruct-q4_K_M.jsonl"],
    "llama3.1:8b": ["results/prose_llama3.1_8b-instruct-q4_K_M_BOS.jsonl"],
}

POLICIES = ["continue-turn", "continue-inline", "continue-instructed",
            "rewind-line", "rewind-half", "restart-merged", "restart-with-trace"]
CEILING = "restart-merged"
# The two full-size models. The cross-model intersection in results.tex is over
# these; the 1.5B baseline is reported alongside, never folded in silently.
MAIN_MODELS = ["qwen2.5:7b", "llama3.1:8b"]


def population(paths):
    """
    Load the canonical population, skipping any pass that is missing.

    A missing file is reported rather than raising, so the report still regenerates while
    a pass is being re-run -- but the skip is printed, because silently dropping the inline
    pass is exactly how the mechanism section came to contradict the main table.
    """
    import os
    present = [p for p in paths if os.path.exists(p)]
    for p in paths:
        if p not in present:
            print("  !! MISSING, excluded from this report: {}".format(p))
    if not present:
        raise FileNotFoundError("none of: " + ", ".join(paths))

    # The base-pass restriction is taken from the FIRST file only -- the main grid.
    #
    # Every pass regenerates the uninterrupted base response, and generation is not
    # bit-reproducible across sessions (65% exact text match; see DECISIONS.md), so the
    # main and inline files disagree on a handful of base verdicts: 245 vs 250 of 300 on
    # qwen. Taking base rows from whichever file happened to load last made the restriction
    # set, and therefore n, depend on load order. One file defines it.
    base = {}
    for r in load([present[0]]):
        if r["kind"] == "base":
            base[r["task_id"]] = r.get("passed")

    rows = load(present)
    interrupted = [r for r in rows
                   if r["kind"] in KIND_ORDER and base.get(r["task_id"])]
    return interrupted, base


def rate(rows, field):
    return 100 * sum(1 for r in rows if r.get(field)) / len(rows) if rows else float("nan")


def bands(rows):
    """Contiguous and exhaustive: f == 0, 0 < f < 0.95, f >= 0.95. Nothing falls through."""
    out = {"none (f = 0)": [], "partial (0 < f < 0.95)": [], "full (f >= 0.95)": []}
    for r in rows:
        f = retracted_fraction(r)
        if f is None:
            continue
        f = min(1.0, f)
        if f == 0:
            out["none (f = 0)"].append(r)
        elif f < 0.95:
            out["partial (0 < f < 0.95)"].append(r)
        else:
            out["full (f >= 0.95)"].append(r)
    return out


def repeated_clause_fraction(text):
    """Fraction of CLAUSES that repeat an earlier clause verbatim -- the prose analogue of
    mechanism.repeated_line_fraction, which counts list items."""
    from .prose import split_sentences
    units = [" ".join(c.strip().lower().split())
             for c, ok in split_sentences(text or "") if ok]
    units = [u for u in units if u]
    if not units:
        return 0.0
    seen, repeats = set(), 0
    for u in units:
        if u in seen:
            repeats += 1
        seen.add(u)
    return repeats / len(units)


def dup_rate(rows):
    """
    Share of responses that re-emit content they had already produced.

    On the list stratum this is `n_items > expected_items`, which is what the paper reports.
    The prose stratum has no item counts at all, so that measure is undefined there (it
    returned nan for every prose cell); those rows fall back to "some clause repeats an
    earlier one verbatim", which is the same phenomenon measured without reference to any
    constraint. The two are not interchangeable and are never averaged together -- a report
    covers one stratum or the other.
    """
    w = [r for r in rows if r.get("expected_items")]
    if w:
        return 100 * sum(1 for r in w if r["n_items"] > r["expected_items"]) / len(w)
    if not rows:
        return float("nan")
    return 100 * sum(1 for r in rows
                     if repeated_clause_fraction(r.get("effective") or "") > 0) / len(rows)


def logistic(rows, tasks, no_count_only=False):
    try:
        import numpy as np
        import statsmodels.api as sm
    except ImportError:
        return None
    sel = []
    for r in rows:
        t = tasks.get(r["task_id"])
        if t is None:
            continue
        active = t["interruptions"][r["kind"]]["active"]
        if no_count_only and any(c["type"] == "item_count" for c in active):
            continue
        f = retracted_fraction(r)
        if f is None:
            continue
        fam = POLICY_FAMILY.get(r["policy"], "continue")
        sel.append((1 if r.get("passed") else 0,
                    [min(1.0, f), float(r["cut"]),
                     repeated_line_fraction(r.get("effective") or ""),
                     1.0 if fam == "rewind" else 0.0,
                     1.0 if fam == "restart" else 0.0],
                    r["task_id"]))
    if len(sel) < 100:
        return None
    y = np.asarray([s[0] for s in sel], float)
    X = sm.add_constant(np.asarray([s[1] for s in sel], float))
    codes = {g: i for i, g in enumerate(sorted({s[2] for s in sel}))}
    g = np.asarray([codes[s[2]] for s in sel])
    fit = sm.GLM(y, X, family=sm.families.Binomial()).fit(
        cov_type="cluster", cov_kwds={"groups": g})
    import math
    names = ["intercept", "retracted_fraction", "cut_point", "repeated_line_frac",
             "family=rewind", "family=restart"]
    rows_out = []
    for i, nm in enumerate(names):
        c, se, p = fit.params[i], fit.bse[i], fit.pvalues[i]
        rows_out.append((nm, math.exp(c), math.exp(c - 1.96 * se),
                         math.exp(c + 1.96 * se), p))
    return {"n": len(y), "clusters": len(codes), "terms": rows_out}


def ci(rows, field, seed=0):
    """Task-clustered percentile bootstrap 95% CI on a pass rate."""
    from .summarize import bootstrap_ci
    by = defaultdict(list)
    for r in rows:
        by[r["task_id"]].append(1 if r.get(field) else 0)
    lo, hi = bootstrap_ci(by, seed=seed)
    return 100 * lo, 100 * hi


def paired_diff(rows, pa, pb, field, seed=0, n_boot=4000):
    """
    Paired bootstrap over tasks of pass(pa) - pass(pb). Paired because both policies are
    applied to the same tasks; comparing marginal CIs would be the wrong test.
    """
    import random
    by = defaultdict(lambda: {"a": [], "b": []})
    for r in rows:
        if r["policy"] == pa:
            by[r["task_id"]]["a"].append(1 if r.get(field) else 0)
        elif r["policy"] == pb:
            by[r["task_id"]]["b"].append(1 if r.get(field) else 0)
    ts = [t for t, v in by.items() if v["a"] and v["b"]]
    if not ts:
        return None

    def d(sample):
        da = na = db = nb = 0
        for t in sample:
            v = by[t]
            da += sum(v["a"]); na += len(v["a"])
            db += sum(v["b"]); nb += len(v["b"])
        return 100 * (da / na - db / nb)

    obs = d(ts)
    rng = random.Random(seed)
    boots = sorted(d([ts[rng.randrange(len(ts))] for _ in ts]) for _ in range(n_boot))
    return obs, boots[int(0.025 * n_boot)], boots[int(0.975 * n_boot) - 1], len(ts)


def paired_acc_gap(rows, policy, seed=0, n_boot=4000):
    """
    Task-clustered paired bootstrap on D_acc = last-turn minus effective, for ONE policy.

    Paired within the row: both verdicts come from the same generation, so the two rates are
    about as dependent as two measurements can be and independent CIs would be meaningless.
    Returns the OBSERVED statistic plus percentile bounds, never the bootstrap mean.
    """
    import random
    by = defaultdict(lambda: {"lt": [], "eff": []})
    for r in rows:
        if r["policy"] == policy:
            by[r["task_id"]]["lt"].append(1 if r.get("lt_passed") else 0)
            by[r["task_id"]]["eff"].append(1 if r.get("passed") else 0)
    ts = [t for t, v in by.items() if v["lt"]]
    if not ts:
        return None

    def d(sample):
        a = n = b = 0
        for t in sample:
            v = by[t]
            a += sum(v["lt"]); b += sum(v["eff"]); n += len(v["lt"])
        return 100 * (a / n - b / n)

    obs = d(ts)
    rng = random.Random(seed)
    boots = sorted(d([ts[rng.randrange(len(ts))] for _ in ts]) for _ in range(n_boot))
    return obs, boots[int(0.025 * n_boot)], boots[int(0.975 * n_boot) - 1], len(ts)


def paired_marginal_identity(rows, pa, pb, field="passed"):
    """
    On a balanced grid the mean over tasks of the per-task difference equals the difference of
    the marginal rates. Returns (marginal, paired, per-task row-count histogram) so a caller can
    print both and show the grid is in fact balanced, rather than asserting that it is.
    """
    by = defaultdict(lambda: {"a": [], "b": []})
    for r in rows:
        if r["policy"] == pa:
            by[r["task_id"]]["a"].append(1 if r.get(field) else 0)
        elif r["policy"] == pb:
            by[r["task_id"]]["b"].append(1 if r.get(field) else 0)
    ts = [t for t, v in by.items() if v["a"] and v["b"]]
    da = sum(sum(by[t]["a"]) for t in ts); na = sum(len(by[t]["a"]) for t in ts)
    db = sum(sum(by[t]["b"]) for t in ts); nb = sum(len(by[t]["b"]) for t in ts)
    marginal = 100 * (da / na - db / nb)
    per_task = [100 * sum(by[t]["a"]) / len(by[t]["a"])
                - 100 * sum(by[t]["b"]) / len(by[t]["b"]) for t in ts]
    paired = sum(per_task) / len(per_task)
    shape = Counter((len(by[t]["a"]), len(by[t]["b"])) for t in ts)
    return marginal, paired, dict(shape), len(ts)


def by_cut(rows):
    cuts = sorted({r["cut"] for r in rows})
    out = {}
    for p in POLICIES:
        s = [r for r in rows if r["policy"] == p]
        if s:
            out[p] = [rate([r for r in s if r["cut"] == c], "passed") for c in cuts]
    return cuts, out


def cost_table(rows, model):
    """No-cache and KV-reuse prompt cost plus generated tokens, for every policy."""
    from .policies import build, model_family
    from .tokens import cost as tok_cost, default_system, render_chat
    tasks = {t["task_id"]: t for t in generate(20260920, 5)}
    try:
        fam = model_family(model)
        sysp = default_system(model)
    except Exception:
        return None
    agg = defaultdict(lambda: [0.0, 0.0, 0.0, 0])
    for r in rows:
        t = tasks.get(r["task_id"])
        if t is None:
            continue
        it = t["interruptions"][r["kind"]]
        pol = "continue" if r["policy"] == "continue-turn" else r["policy"]
        try:
            pr = build(pol, t, it, r.get("partial") or "", model=model)
        except ValueError:
            continue
        text = (pr.raw_prompt if pr.raw_prompt is not None
                else render_chat(fam, pr.messages, system=sysp))
        nc, kv = tok_cost(model, fam, text, t["prompt"], r.get("partial") or "")
        a = agg[r["policy"]]
        a[0] += nc; a[1] += kv; a[2] += r.get("regen_tokens", 0); a[3] += 1
    return agg


def task_mix(rows, tasks):
    """Effective pass rate split by whether an item_count constraint is in force."""
    split = {True: defaultdict(list), False: defaultdict(list)}
    for r in rows:
        t = tasks.get(r["task_id"])
        if t is None:
            continue
        active = t["interruptions"][r["kind"]]["active"]
        split[any(c["type"] == "item_count" for c in active)][r["policy"]].append(r)
    return split


def marker_sensitivity(rows, tasks):
    """Failures that would pass if bullet markers were ignored (upper bound)."""
    from .summarize import _relaxed_item_count
    from .verifiers import check
    out = defaultdict(lambda: [0, 0])
    for r in rows:
        if r.get("passed"):
            continue
        t = tasks.get(r["task_id"])
        if t is None:
            continue
        active = t["interruptions"][r["kind"]]["active"]
        text = r.get("effective") or ""
        counts = [c for c in active if c["type"] == "item_count"]
        others = [c for c in active if c["type"] != "item_count"]
        mo = (bool(counts)
              and all(check(text, c) for c in others)
              and not all(check(text, c) for c in counts)
              and all(_relaxed_item_count(text) == int(c["n"]) for c in counts))
        cell = out[r["policy"]]
        cell[1] += 1
        if mo:
            cell[0] += 1
    return out


def realized_fractions(rows):
    from .summarize import _quantiles
    cuts = sorted({r["cut"] for r in rows})
    out = []
    for p in POLICIES:
        if p.startswith("restart"):
            continue
        for c in cuts:
            fr = [retracted_fraction(r) for r in rows
                  if r["policy"] == p and r["cut"] == c]
            fr = [min(1.0, f) for f in fr if f is not None]
            if fr:
                out.append((p, c, len(fr)) + _quantiles(fr))
    return out


def full_retraction_families(rows):
    """Rewind vs restart among rows retracting >= 95% -- the re-prompting confound check."""
    fam = defaultdict(list)
    for r in rows:
        f = retracted_fraction(r)
        if f is not None and min(1.0, f) >= 0.95:
            k = POLICY_FAMILY.get(r["policy"], "continue")
            fam[k].append(1 if r.get("passed") else 0)
    return {k: (100 * sum(v) / len(v), len(v)) for k, v in fam.items() if v}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", default="tasks.jsonl")
    ap.add_argument("--stratum", choices=["list", "prose"], default="list",
                    help="'list' is the main grid; 'prose' is the clause-unit stratum. The "
                         "two are reported separately and never pooled -- the rewind "
                         "policies do not mean the same thing in each.")
    a = ap.parse_args(argv)

    # Captured under its own name: `a` is shadowed by a loop variable further down main().
    STRATUM = a.stratum
    if a.stratum == "prose":
        from .prose import generate_prose
        tasks = {t["task_id"]: t for t in generate_prose()}
        models = PROSE_MODELS
        banner = "CANONICAL POPULATION [PROSE STRATUM] - clause-unit rewinds, base-pass restricted"
    else:
        tasks = {t["task_id"]: t for t in generate(20260920, 5)}
        models = MODELS
        banner = "CANONICAL POPULATION - rescored, inline-included, base-pass restricted"

    print("=" * 78)
    print(banner)
    print("=" * 78)

    # Total generations across every file this population is built from, printed so the
    # headline count in the paper is not a sum done by hand.
    import os as _os
    _tot = 0
    for _paths in models.values():
        for _p in _paths:
            if _os.path.exists(_p):
                _tot += sum(1 for _ in io.open(_p, encoding="utf-8"))
    print("generations in these files: {}".format(_tot))

    store = {}
    for name, paths in models.items():
        try:
            rows, base = population(paths)
        except FileNotFoundError as e:
            print("\n{}: missing file ({})".format(name, e))
            continue
        store[name] = rows
        npass = sum(1 for v in base.values() if v)
        print()
        print("### {}   base pass {}/{} ({:.1f}%)   interrupted n={}".format(
            name, npass, len(base), 100 * npass / len(base), len(rows)))
        ceil_eff = rate([r for r in rows if r["policy"] == CEILING], "passed")
        print("  {:<21}{:>9}{:>11}{:>9}{:>9}{:>8}{:>9}{:>8}".format(
            "policy", "eff", "last-turn", "D_acc", "D_ceil", "retr_w", "dup%", "tok"))
        for p in POLICIES:
            s = [r for r in rows if r["policy"] == p]
            if not s:
                continue
            e, l = rate(s, "passed"), rate(s, "lt_passed")
            print("  {:<21}{:>8.1f}%{:>10.1f}%{:>+9.1f}{:>+9.1f}{:>8.1f}{:>8.1f}%{:>8.1f}"
                  .format(p, e, l, l - e, ceil_eff - e,
                          sum(r.get("retracted_words", 0) for r in s) / len(s),
                          dup_rate(s), sum(token_cost(r) for r in s) / len(s)))

    for name, rows in store.items():
        print()
        print("### {}   retraction bands (contiguous, exhaustive)".format(name))
        bd = bands(rows)
        tot = sum(len(v) for v in bd.values())
        print("  band total {} of {} interrupted rows".format(tot, len(rows)))
        print("  {:<24}{:>8}{:>9}{:>10}{:>11}{:>9}{:>10}".format(
            "band", "n", "pass", "inertia", "displace", "both", "dup%"))
        for k, v in bd.items():
            if not v:
                continue
            c = Counter(r["label"] for r in v)
            n = len(v)
            print("  {:<24}{:>8}{:>8.1f}%{:>9.1f}%{:>10.1f}%{:>10.1f}%{:>9.1f}%".format(
                k, n, 100 * c["pass"] / n, 100 * c["inertia"] / n,
                100 * c["displacement"] / n, 100 * c["both"] / n, dup_rate(v)))

        print()
        print("  two-factor view of the f = 0 band (prefix fully kept):")
        print("  {:<24}{:>8}{:>9}{:>9}".format("policy", "n", "pass", "dup%"))
        for p in ("continue-turn", "continue-instructed", "continue-inline"):
            s = [r for r in bd["none (f = 0)"] if r["policy"] == p]
            if s:
                print("  {:<24}{:>8}{:>8.1f}%{:>8.1f}%".format(
                    p, len(s), rate(s, "passed"), dup_rate(s)))

    # A stratum with no item_count anywhere (the prose stratum) would fit the no-count model
    # on exactly the same rows as the full one, so the second fit is skipped rather than
    # printed twice under two names.
    any_count = any(c["type"] == "item_count"
                    for t in tasks.values() for c in t["constraints"])
    for name, rows in store.items():
        for nco in ((False, True) if any_count else (False,)):
            try:
                r = logistic(rows, tasks, no_count_only=nco)
            except Exception as e:
                # A rank-deficient design is what a partially complete run looks like; say so
                # and carry on rather than losing the whole report to it.
                print()
                print("### {}   logistic  [{}]  NOT FITTED: {}".format(
                    name, "no item_count rows" if nco else "all interrupted rows",
                    type(e).__name__))
                continue
            if r is None:
                continue
            print()
            print("### {}   logistic  [{}]".format(
                name, "no item_count rows" if nco else "all interrupted rows"))
            print("  n = {}, {} task clusters".format(r["n"], r["clusters"]))
            print("  {:<22}{:>26}{:>10}".format("term", "odds ratio [95% CI]", "p"))
            for nm, o, lo, hi, p in r["terms"]:
                print("  {:<22}{:>26}{:>10.4f}".format(
                    nm, "{:.2f} [{:.2f}, {:.2f}]".format(o, lo, hi), p))

    # ---------------------------------------------------------------- CIs on the main table
    for name, rows in store.items():
        print()
        print("### {}   effective pass rate with 95% CI".format(name))
        print("  {:<22}{:>26}".format("policy", "effective [95% CI]"))
        for p in POLICIES:
            s = [r for r in rows if r["policy"] == p]
            if s:
                lo, hi = ci(s, "passed")
                print("  {:<22}{:>26}".format(
                    p, "{:.1f}% [{:.1f}, {:.1f}]".format(rate(s, "passed"), lo, hi)))

    # ---------------------------------------------------------------- H0 paired bootstrap
    print()
    print("### H0 paired bootstrap: continue-turn minus restart-merged (same tasks)")
    print("  {:<14}{:<12}{:>30}{:>8}".format("model", "rule", "difference [95% CI]", "tasks"))
    for name, rows in store.items():
        for field, lbl in (("lt_passed", "last-turn"), ("passed", "effective")):
            r = paired_diff(rows, "continue-turn", "restart-merged", field)
            if r:
                o, lo, hi, nt = r
                sig = "" if (lo < 0 < hi) else "  *"
                print("  {:<14}{:<12}{:>30}{:>8}{}".format(
                    name, lbl, "{:+.1f} [{:+.1f}, {:+.1f}]".format(o, lo, hi), nt, sig))
    print("  * = interval excludes zero")

    # ---------------------------------------------------------------- H4 paired bootstrap
    print()
    # ------------------------------------------- paired == marginal on a balanced grid
    # A reviewer asked whether the paired routine reports the observed statistic or the
    # bootstrap mean. It reports the observed statistic; this prints the arithmetic that
    # shows it, and fails loudly if the identity ever stops holding.
    print()
    print("### paired vs marginal identity: continue-turn minus {} (effective)".format(CEILING))
    print("  {:<14}{:>12}{:>12}{:>12}{:>8}  {}".format(
        "model", "marginal", "paired", "|diff|", "tasks", "rows per task (ct,ceil)"))
    for name, rows in store.items():
        marginal, paired, shape, ntasks = paired_marginal_identity(
            rows, "continue-turn", CEILING)
        ok = abs(marginal - paired) < 1e-9
        # The identity holds only on a BALANCED grid, so distinguish the two ways it can
        # fail. An incomplete run is unbalanced by construction and must not be reported as
        # a bug -- that would make the check cry wolf on every mid-run report. A balanced
        # grid whose identity fails is the real thing, and stops the run.
        balanced = len(shape) == 1 and len(set(next(iter(shape)))) == 1
        print("  {:<14}{:>12.4f}{:>12.4f}{:>12.2e}{:>8}  {}{}".format(
            name, marginal, paired, abs(marginal - paired), ntasks, shape,
            "" if ok else ("   <<< IDENTITY BROKEN" if balanced
                           else "   (grid incomplete -- identity not expected to hold)")))
        assert ok or not balanced, (
            "paired != marginal for {} on a BALANCED grid -- the paired routine is not "
            "reporting the observed statistic, or the populations differ".format(name))

    # ------------------------------------------------------- D_acc with intervals
    print()
    print("### D_acc = last-turn minus effective, paired bootstrap (same generation)")
    print("  {:<14}{:<22}{:>26}{:>8}".format("model", "policy", "D_acc [95% CI]", "tasks"))
    for name, rows in store.items():
        for p in POLICIES:
            g = paired_acc_gap(rows, p)
            if not g:
                continue
            obs, lo, hi, nt = g
            spans = lo <= 0 <= hi
            print("  {:<14}{:<22}{:>26}{:>8}{}".format(
                name, p, "{:+.1f} [{:+.1f}, {:+.1f}]".format(obs, lo, hi), nt,
                "   spans zero" if spans else ""))

    print()
    print("### H4 paired bootstrap: continue-inline minus continue-turn (effective)")
    for name, rows in store.items():
        r = paired_diff(rows, "continue-inline", "continue-turn", "passed")
        if r:
            o, lo, hi, nt = r
            print("  {:<14}{:>30}{:>8} tasks".format(
                name, "{:+.1f} [{:+.1f}, {:+.1f}]".format(o, lo, hi), nt))

    # ---------------------------------------------------------------- by cut point
    for name, rows in store.items():
        cuts, tbl = by_cut(rows)
        print()
        print("### {}   effective pass rate by cut point".format(name))
        print("  {:<22}".format("policy") + "".join("{:>10}".format(c) for c in cuts))
        for p in POLICIES:
            if p in tbl:
                print("  {:<22}".format(p) + "".join("{:>9.1f}%".format(v) for v in tbl[p]))

    # ---------------------------------------------------------------- cost
    # cost_table needs the model's own system prompt, which it reads from Ollama. If Ollama
    # is not running the whole section used to vanish silently -- and the paper's cost
    # figures then failed the checker with no indication why. Say so loudly instead.
    for name, rows in store.items():
        model = rows[0]["model"]
        agg = cost_table(rows, model)
        if not agg:
            print()
            print("### {}   cost per interrupted generation".format(name))
            print("  !! NOT COMPUTED. cost_table() returned nothing -- usually because Ollama")
            print("     is not running (it is queried for the model's system prompt). Start it")
            print("     and regenerate, or the paper's cost figures cannot be verified.")
            continue
        print()
        print("### {}   cost per interrupted generation (deterministic GGUF tokenisation)"
              .format(name))
        print("  {:<22}{:>12}{:>12}{:>10}{:>13}{:>13}".format(
            "policy", "prompt_nc", "prompt_kv", "gen", "TOTAL_nc", "TOTAL_kv"))
        for p in POLICIES:
            if p not in agg:
                continue
            nc, kv, g, n = agg[p]
            print("  {:<22}{:>12.1f}{:>12.1f}{:>10.1f}{:>13.1f}{:>13.1f}".format(
                p, nc / n, kv / n, g / n, (nc + g) / n, (kv + g) / n))

    # ---------------------------------------------------------------- failure modes
    for name, rows in store.items():
        print()
        print("### {}   failure-mode counts (effective response)".format(name))
        print("  {:<22}{:>8}{:>10}{:>14}{:>8}{:>8}".format(
            "policy", "pass", "inertia", "displacement", "both", "n"))
        for p in POLICIES:
            s = [r for r in rows if r["policy"] == p]
            if not s:
                continue
            c = Counter(r["label"] for r in s)
            print("  {:<22}{:>8}{:>10}{:>14}{:>8}{:>8}".format(
                p, c["pass"], c["inertia"], c["displacement"], c["both"], len(s)))

    # ---------------------------------------------------------------- task-mix split
    for name, rows in store.items():
        sp = task_mix(rows, tasks)
        cw = rate(sp[True].get(CEILING, []), "passed")
        co = rate(sp[False].get(CEILING, []), "passed")
        print()
        print("### {}   split by whether item_count is in force".format(name))
        print("  ceiling: {:.1f}% with a count, {:.1f}% without".format(cw, co))
        print("  {:<22}{:>12}{:>9}{:>12}{:>9}".format(
            "policy", "WITH", "D_ceil", "WITHOUT", "D_ceil"))
        for p in POLICIES:
            a, b = sp[True].get(p, []), sp[False].get(p, [])
            if not a and not b:
                continue
            ra, rb = rate(a, "passed"), rate(b, "passed")
            print("  {:<22}{:>11.1f}%{:>9.1f}{:>11.1f}%{:>9.1f}".format(
                p, ra, cw - ra, rb, co - rb))
        n_ct = sum(1 for t in tasks.values()
                   if any(c["type"] == "item_count" for c in t["constraints"]))
        print("  tasks carrying a count constraint: {}/{}".format(n_ct, len(tasks)))
        s = sp[True].get("continue-turn", [])
        if s:
            print("  continue-turn with a count: {} passes of {} rows".format(
                sum(1 for r in s if r["passed"]), len(s)))

    # ---------------------------------------------------------------- marker sensitivity
    for name, rows in store.items():
        ms = marker_sensitivity(rows, tasks)
        print()
        print("### {}   marker-only failures (would pass if markers ignored)".format(name))
        print("  {:<22}{:>20}".format("policy", "marker-only / failures"))
        tot = [0, 0]
        for p in POLICIES:
            if p not in ms:
                continue
            mo, n = ms[p]
            tot[0] += mo; tot[1] += n
            print("  {:<22}{:>20}".format(p, "{}/{}  {:.1f}%".format(
                mo, n, 100 * mo / n if n else float("nan"))))
        if tot[1]:
            print("  {:<22}{:>20}".format("ALL", "{}/{}  {:.1f}%".format(
                tot[0], tot[1], 100 * tot[0] / tot[1])))

        # Relaxing markers is the most permissive reading of our item counter, so it bounds
        # how much of the headline could be a formatting artefact. It has to be printed, not
        # derived by hand in the prose: D_ceil WIDENS under the relaxation, which is the
        # claim the section makes, and a hand-computed claim is one nobody can re-check.
        def _relaxed(pol):
            sub = [r for r in rows if r["policy"] == pol]
            if not sub:
                return None
            passes = sum(1 for r in sub if r.get("passed"))
            flips = ms.get(pol, (0, 0))[0]
            return 100 * passes / len(sub), 100 * (passes + flips) / len(sub)

        cheap, ceil_ = _relaxed("continue-turn"), _relaxed(CEILING)
        if cheap and ceil_:
            print("  marker-relaxed: ceiling {:.1f}% -> {:.1f}%,"
                  " continue-turn {:.1f}% -> {:.1f}%,"
                  " D_ceil {:.1f} -> {:.1f}".format(
                      ceil_[0], ceil_[1], cheap[0], cheap[1],
                      ceil_[0] - cheap[0], ceil_[1] - cheap[1]))

    # ---------------------------------------------------------------- realized fractions
    for name, rows in store.items():
        print()
        print("### {}   realized retracted fraction per policy x cut".format(name))
        print("  {:<22}{:>6}{:>7}{:>7}{:>8}{:>8}{:>7}{:>7}".format(
            "policy", "cut", "n", "min", "p25", "median", "p75", "max"))
        for p, c, n, mn, q1, md, q3, mx in realized_fractions(rows):
            print("  {:<22}{:>6.2f}{:>7}{:>7.2f}{:>8.2f}{:>8.2f}{:>7.2f}{:>7.2f}".format(
                p, c, n, mn, q1, md, q3, mx))

    # ---------------------------------------------------------------- family check at f>=0.95
    for name, rows in store.items():
        fr = full_retraction_families(rows)
        if fr:
            print()
            print("### {}   at retraction >= 0.95, by policy family".format(name))
            for k, (r_, n_) in sorted(fr.items()):
                print("  {:<12}{:>8.1f}%  (n={})".format(k, r_, n_))

    # ---------------------------------------------------------------- intersection
    basesets = {}
    for name, paths in models.items():
        if name in store:
            _, _base = population(paths)
            basesets[name] = {k for k, v in _base.items() if v}

    def _intersection_report(group, label):
        group = [g for g in group if g in basesets]
        if len(group) < 2:
            return
        inter = set.intersection(*(basesets[g] for g in group))
        print()
        print("### cross-model intersection of base-passing tasks [{}]".format(label))
        for g in group:
            print("  {:<14}{} tasks".format(g, len(basesets[g])))
        print("  {:<14}{} tasks".format("INTERSECTION", len(inter)))
        if not inter:
            return
        print()
        print("  {:<14}{:<22}{:>26}{:>9}".format(
            "model", "policy", "effective [95% CI]", "D_ceil"))
        for g in group:
            sub = [r for r in store[g] if r["task_id"] in inter]
            c = rate([r for r in sub if r["policy"] == CEILING], "passed")
            for p in ("continue-turn", "continue-inline", CEILING):
                cell = [r for r in sub if r["policy"] == p]
                if not cell:
                    continue
                lo, hi = ci(cell, "passed")
                print("  {:<14}{:<22}{:>26}{:>9.1f}".format(
                    g, p, "{:.1f}% [{:.1f}, {:.1f}]".format(
                        rate(cell, "passed"), lo, hi), c - rate(cell, "passed")))

    # The paper's claim is over the two full-size models; that is printed first and is the one
    # results.tex cites. The all-model set follows when a third model is loaded.
    _intersection_report(MAIN_MODELS, "full-size models -- cited in results.tex")
    if len(basesets) > len(MAIN_MODELS):
        _intersection_report(list(models), "all models incl. small baseline")

    # ---------------------------------------------------------------- full (unrestricted) set
    # The paper reports base-pass-restricted figures throughout, and says so. Referees ask for
    # the unrestricted numbers, and one claim depends on them: the restart pair's order
    # REVERSES between the restricted and full sets, which is why we never rank them.
    print()
    print("### FULL SET (no base-pass restriction) -- every interrupted row")
    for name, paths in models.items():
        if name not in store:
            continue
        import os as _os2
        allrows = [r for r in load([p for p in paths if _os2.path.exists(p)])
                   if r["kind"] in KIND_ORDER]
        if not allrows:
            continue
        ceil_full = rate([r for r in allrows if r["policy"] == CEILING], "passed")
        print()
        print("  {}   n={} (restricted n={})".format(name, len(allrows), len(store[name])))
        print("  {:<22}{:>10}{:>12}{:>10}{:>14}".format(
            "policy", "eff", "last-turn", "D_ceil", "restricted"))
        for p in POLICIES:
            cell = [r for r in allrows if r["policy"] == p]
            rest = [r for r in store[name] if r["policy"] == p]
            if not cell:
                continue
            print("  {:<22}{:>9.1f}%{:>11.1f}%{:>+10.1f}{:>13.1f}%".format(
                p, rate(cell, "passed"), rate(cell, "lt_passed"),
                ceil_full - rate(cell, "passed"),
                rate(rest, "passed") if rest else float("nan")))

    # ------------------------------------------------- prose-axis subset (format control)
    # Only meaningful on the list stratum: on the prose stratum every row already satisfies
    # the filter, so the "subset" would be the whole population.
    if STRATUM == "list":
        PROSE_AXIS_TYPES = {"required_keyword", "ends_with", "forbidden_word", "word_limit"}
        print()
        print("### prose-axis subset of the LIST stratum (constraint mix held fixed)")
        print("    list tasks whose ACTIVE constraints use only the four axes the prose")
        print("    stratum carries: required_keyword, ends_with, forbidden_word, word_limit.")
        print("    Compare its D_ceil against the prose stratum's to separate FORMAT from")
        print("    CONSTRAINT MIX. Run: python -m interrupt.canonical --stratum prose")
        for name, rows in store.items():
            def _prose_axis(r):
                t = tasks.get(r["task_id"])
                if t is None:
                    return False
                return all(c["type"] in PROSE_AXIS_TYPES
                           for c in t["interruptions"][r["kind"]]["active"])
            sub = [r for r in rows if _prose_axis(r)]
            if not sub:
                print("  {:<14} (no matching rows)".format(name))
                continue
            ceil_sub = rate([r for r in sub if r["policy"] == CEILING], "passed")
            ceil_all = rate([r for r in rows if r["policy"] == CEILING], "passed")
            print()
            print("  {}   n={} of {}   {} tasks   ceiling {:.1f}% (full grid {:.1f}%)".format(
                name, len(sub), len(rows), len({r["task_id"] for r in sub}),
                ceil_sub, ceil_all))
            print("  {:<22}{:>26}{:>9}{:>12}".format(
                "policy", "effective [95% CI]", "D_ceil", "full D_ceil"))
            for p in POLICIES:
                cell = [r for r in sub if r["policy"] == p]
                allc = [r for r in rows if r["policy"] == p]
                if not cell or not allc:
                    continue
                lo, hi = ci(cell, "passed")
                e, ea = rate(cell, "passed"), rate(allc, "passed")
                print("  {:<22}{:>26}{:>+9.1f}{:>+12.1f}".format(
                    p, "{:.1f}% [{:.1f}, {:.1f}]".format(e, lo, hi),
                    ceil_sub - e, ceil_all - ea))

    # ---------------------------------------------------------------- prefix echo
    # Does the model re-emit text the user has already seen?
    #
    # `dup%` above is `n_items > expected_items`, which is undefined wherever no item count
    # exists -- i.e. on the whole prose stratum. That left the central mechanism claim
    # unmeasurable exactly where it was being questioned. echo_ngram compares the prefix
    # against the continuation and depends on no constraint, so the two strata are directly
    # comparable on it.
    #
    # A policy that retracts everything has an empty prefix and scores 0.000. That is the
    # measure agreeing that a restart cannot echo, not an artefact.
    from .echo import recover_prefix, row_echo, word_limit_binding
    unit = "clause" if STRATUM == "prose" else "item"
    print()
    print("### prefix echo: is the continuation re-emitting the prefix?  [unit = {}]".format(unit))
    print("    echo_ngram = share of continuation 5-grams already present in the prefix")
    print("    echo_unit  = share of continuation {}s that verbatim repeat a prefix {}"
          .format(unit, unit))
    for name, rows in store.items():
        rec = sum(1 for r in rows if recover_prefix(r) is not None)
        print()
        print("  {}   n={}   prefix recovered {}/{} ({:.1f}%)".format(
            name, len(rows), rec, len(rows), 100 * rec / len(rows) if rows else float("nan")))
        print("  {:<22}{:>12}{:>12}{:>16}".format(
            "policy", "echo_ngram", "echo_unit", "share echo>0.5"))
        for p in POLICIES:
            cell = [r for r in rows if r["policy"] == p]
            if not cell:
                continue
            vals = [row_echo(r, unit) for r in cell]
            g = [a for a, b in vals if a is not None]
            u = [b for a, b in vals if b is not None]
            if not g:
                continue
            print("  {:<22}{:>12.3f}{:>12.3f}{:>15.1f}%".format(
                p, sum(g) / len(g), sum(u) / len(u),
                100 * sum(1 for x in g if x > 0.5) / len(g)))

    # ------------------------------------------------- length inflation vs the base response
    # An independent check on prefix echo that uses nothing but a word count: if the model
    # re-emits, the delivered response is longer than the uninterrupted base for the same
    # task. Two measures built on different information agreeing is what makes the
    # re-emission claim safe to rest a section on.
    print()
    print("### length inflation: effective response vs this task's own base response")
    for name, paths in models.items():
        if name not in store:
            continue
        import os
        blen = {}
        for r in load([p for p in paths if os.path.exists(p)]):
            if r["kind"] == "base":
                blen[r["task_id"]] = len((r.get("effective") or "").split())
        rows = [r for r in store[name] if r["task_id"] in blen]
        if not rows:
            continue
        print()
        print("  {}   {:<20}{:>14}{:>16}".format(name, "policy", "mean words", "vs base"))
        for p in POLICIES:
            cell = [r for r in rows if r["policy"] == p]
            if not cell:
                continue
            ratio = [len((r.get("effective") or "").split()) / max(1, blen[r["task_id"]])
                     for r in cell]
            print("  {:<14}{:<20}{:>14.1f}{:>15.2f}x".format(
                "", p,
                sum(len((r.get("effective") or "").split()) for r in cell) / len(cell),
                sum(ratio) / len(ratio)))

    # ------------------------------------------------------- word_limit binding rate
    # A limit sized for a list may simply never bind on prose, which would explain a flat
    # prose result without any claim about re-emission. Reported so the two explanations can
    # be told apart.
    print()
    print("### word_limit binding rate")
    print("  {:<16}{:>12}{:>10}{:>10}{:>18}".format(
        "model", "rows w/ limit", "exceed", "pct", "median words/limit"))
    for name, rows in store.items():
        have, exceed, med = word_limit_binding(rows, tasks)
        if not have:
            continue
        print("  {:<16}{:>12}{:>10}{:>9.1f}%{:>18.2f}".format(
            name, have, exceed, 100 * exceed / have, med))

    # ---------------------------------------------------------------- truncation
    # The 1.5B baseline ran at num_predict 300 and hits the cap an order of magnitude more
    # often than the 7-8B models. Its absolute levels are therefore partly truncation-limited
    # and the paper says so; these are the figures that claim rests on.
    print()
    print("### token-cap truncation (regen_tokens >= num_predict)")
    print("  {:<14}{:>10}{:>12}{:>14}{:>14}".format(
        "model", "capped", "capped %", "pass|capped", "pass|uncapped"))
    for name, rows in store.items():
        cap = [r for r in rows
               if (r.get("regen_tokens") or 0) >= (r.get("num_predict") or 300)]
        unc = [r for r in rows
               if (r.get("regen_tokens") or 0) < (r.get("num_predict") or 300)]
        pr = lambda g: (100 * sum(1 for r in g if r.get("passed")) / len(g)) if g else float("nan")
        print("  {:<14}{:>10}{:>11.1f}%{:>13.1f}%{:>13.1f}%".format(
            name, len(cap), 100 * len(cap) / len(rows), pr(cap), pr(unc)))
        worst = sorted(POLICIES,
                       key=lambda p: -(sum(1 for r in cap if r["policy"] == p)
                                       / max(1, sum(1 for r in rows if r["policy"] == p))))[0]
        wc = sum(1 for r in cap if r["policy"] == worst)
        wn = sum(1 for r in rows if r["policy"] == worst)
        wu = [r for r in unc if r["policy"] == worst]
        ceil_u = [r for r in unc if r["policy"] == CEILING]
        print("      most-truncated policy: {:<20} {:.1f}% capped"
              "   uncapped pass {:.1f}% vs ceiling {:.1f}%".format(
                  worst, 100 * wc / wn, pr(wu), pr(ceil_u)))

    # ------------------------------------------------- C1: restart pair, PAIRED bootstrap
    # The paper previously called the restart pair "statistically indistinguishable" on the
    # strength of overlapping MARGINAL intervals -- the exact comparison Sec. 5.3 says is
    # wrong when both policies are applied to the same tasks. This is the paired test.
    print()
    print("### restart pair paired bootstrap: restart-with-trace minus restart-merged (effective)")
    print("  {:<14}{:>28}{:>8}".format("model", "difference [95% CI]", "tasks"))
    for name, rows in store.items():
        r = paired_diff(rows, "restart-with-trace", CEILING, "passed")
        if not r:
            continue
        obs, lo, hi, nt = r
        print("  {:<14}{:>28}{:>8}{}".format(
            name, "{:+.1f} [{:+.1f}, {:+.1f}]".format(obs, lo, hi), nt,
            "" if lo <= 0 <= hi else "  *"))
    print("  * = interval excludes zero")

    # ------------------------------------------------- C2: bands with continue-inline removed
    # "Partial retraction is no better than none" holds in the pooled bands only because
    # continue-inline sits in the f = 0 band: it retracts nothing and passes well. Removing it
    # reverses the ordering, so the sensitivity has to be reported rather than assumed away.
    print()
    print("### retraction bands EXCLUDING continue-inline (sensitivity on the f=0 band)")
    print("  {:<14}{:<24}{:>8}{:>9}".format("model", "band", "n", "pass"))
    for name, rows in store.items():
        noinline = [r for r in rows if r["policy"] != "continue-inline"]
        bd = bands(noinline)
        for k, v in bd.items():
            if not v:
                continue
            print("  {:<14}{:<24}{:>8}{:>8.1f}%".format(name, k, len(v), rate(v, "passed")))

    # ------------------------------------- C3: instruction vs splice, measured by prefix echo
    # The duplication measure is undefined wherever no item count exists, i.e. across the
    # whole prose stratum, so the instruction-versus-splice comparison needs a quantity
    # defined on both strata. Prefix echo is.
    print()
    print("### instruction vs splice position, by prefix echo")
    print("    share = (echo_turn - echo_instructed) / (echo_turn - echo_inline)")
    from .echo import row_echo as _row_echo
    _unit = "clause" if STRATUM == "prose" else "item"
    print("  {:<14}{:>12}{:>14}{:>12}{:>10}".format(
        "model", "echo_turn", "echo_instr", "echo_inline", "share"))
    for name, rows in store.items():
        def _mean_echo(pol):
            cell = [r for r in rows if r["policy"] == pol]
            vals = [a for a, _ in (_row_echo(r, _unit) for r in cell) if a is not None]
            return sum(vals) / len(vals) if vals else float("nan")
        t = _mean_echo("continue-turn")
        i = _mean_echo("continue-instructed")
        n = _mean_echo("continue-inline")
        denom = t - n
        share = (100 * (t - i) / denom) if denom else float("nan")
        print("  {:<14}{:>12.3f}{:>14.3f}{:>12.3f}{:>9.0f}%".format(name, t, i, n, share))

    # ------------------------------------------------- instruction vs splice on duplication
    print()
    print("### duplication reduction: instruction vs splice position (f = 0 only)")
    for name, rows in store.items():
        z = [r for r in rows if (retracted_fraction(r) or 0) == 0]
        d = {p: dup_rate([r for r in z if r["policy"] == p])
             for p in ("continue-turn", "continue-instructed", "continue-inline")}
        if any(d[k] != d[k] for k in d):
            continue
        instr = d["continue-turn"] - d["continue-instructed"]
        splice = d["continue-turn"] - d["continue-inline"]
        print("  {:<14} turn {:.1f}%  instructed {:.1f}%  inline {:.1f}%".format(
            name, d["continue-turn"], d["continue-instructed"], d["continue-inline"]))
        print("  {:<14} instruction saves {:.1f} pts, splice saves {:.1f} pts "
              "-> instruction recovers {:.0f}% of what splice does".format(
                  "", instr, splice, 100 * instr / splice if splice else float("nan")))


if __name__ == "__main__":
    main()
