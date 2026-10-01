"""
verify_complete.py - Phase 2 acceptance gate: "no missing cells".

A run that finishes is not the same as a run that is complete. This checks the results file
against the grid it was supposed to produce and reports, per model:

  * missing cells      - a (task, kind, policy, cut) combination with no row
  * duplicate cells    - the same combination written twice (a resume bug would cause this)
  * missing base rows  - a task whose uninterrupted response was never generated
  * empty generations  - rows whose response came back blank
  * provenance spread  - more than one model tag / quantization / seed in one file

Exit code is non-zero when anything is wrong, so it can gate the analysis step.

    python -m interrupt.verify_complete results/qwen2.5_7b-instruct-q4_K_M.jsonl
"""
import argparse
import json
import sys
from collections import Counter, defaultdict

from .policies import POLICIES, canon
from .run import DEFAULT_CUTS, KINDS
from .tasks import generate


def expected_cells(tasks, kinds, cuts, policies, model):
    """Every (task, kind, policy, cut) the grid should contain, plus one base per task."""
    cells = set()
    for t in tasks:
        cells.add((t["task_id"], "base", "base", 0.0))
        for cut in cuts:
            for kind in kinds:
                if kind not in t["interruptions"]:
                    continue
                for p in policies:
                    cells.add((t["task_id"], kind, p, cut))
    return cells


def check(path, tasks, kinds, cuts, policies):
    seen = Counter()
    empties = []
    bad_json = 0
    stamps = defaultdict(set)
    max_prompt = 0
    max_prompt_key = None
    ctx_violations = []

    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                bad_json += 1
                continue
            key = (r.get("task_id"), r.get("kind"), canon(r.get("policy", "")), r.get("cut"))
            seen[key] += 1
            for fld in ("model", "quantization", "ollama_version", "seed",
                        "num_predict", "num_ctx", "processor"):
                if fld in r:
                    stamps[fld].add(r[fld])
            if not (r.get("effective") or "").strip():
                empties.append(key)

            # A prompt that reaches num_ctx is silently truncated by the server, which
            # would corrupt the row without any error surfacing. Assert the headroom.
            ptok = r.get("prompt_tokens") or 0
            nctx = r.get("num_ctx")
            if ptok > max_prompt:
                max_prompt, max_prompt_key = ptok, key
            if nctx and ptok >= nctx:
                ctx_violations.append((key, ptok, nctx))

    # Policy labels are canonicalised above, so compare against canonical names too.
    expected = {(a, b, canon(c), d)
                for (a, b, c, d) in expected_cells(tasks, kinds, cuts, policies, None)}
    got = set(seen)
    missing = expected - got
    extra = got - expected
    dupes = {k: n for k, n in seen.items() if n > 1}

    return {
        "expected": len(expected), "got": len(got), "rows": sum(seen.values()),
        "missing": missing, "extra": extra, "dupes": dupes,
        "empties": empties, "bad_json": bad_json, "stamps": stamps,
        "max_prompt": max_prompt, "max_prompt_key": max_prompt_key,
        "ctx_violations": ctx_violations,
    }


def report(path, res, verbose=False):
    ok = True
    print("=" * 74)
    print(path)
    print("=" * 74)
    print("  expected cells : {}".format(res["expected"]))
    print("  distinct cells : {}".format(res["got"]))
    print("  rows in file   : {}".format(res["rows"]))

    pct = 100 * res["got"] / max(1, res["expected"])
    print("  completeness   : {:.2f}%".format(pct))

    if res["bad_json"]:
        # One truncated final line is normal after a kill; the runner regenerates it.
        print("  truncated lines: {}  (skipped on read; regenerated on resume)"
              .format(res["bad_json"]))

    print()
    if res["missing"]:
        ok = False
        print("  MISSING {} cells".format(len(res["missing"])))
        by_policy = Counter(k[2] for k in res["missing"])
        by_kind = Counter(k[1] for k in res["missing"])
        print("    by policy:", dict(by_policy))
        print("    by kind  :", dict(by_kind))
        if verbose:
            for k in sorted(res["missing"])[:40]:
                print("      ", k)
    else:
        print("  no missing cells")

    if res["dupes"]:
        ok = False
        print("  DUPLICATE cells: {}  <- resume wrote a cell twice".format(len(res["dupes"])))
        if verbose:
            for k, n in list(res["dupes"].items())[:20]:
                print("      ", k, "x", n)

    if res["extra"]:
        print("  cells not in the expected grid: {}".format(len(res["extra"])))
        if verbose:
            for k in sorted(res["extra"])[:20]:
                print("      ", k)

    if res["empties"]:
        ok = False
        print("  EMPTY generations: {}  <- model returned nothing".format(len(res["empties"])))
        if verbose:
            for k in res["empties"][:20]:
                print("      ", k)

    # Context headroom. A prompt at or above num_ctx is truncated server-side with no
    # error, so this is an assertion, not a statistic.
    ctxs = sorted(res["stamps"].get("num_ctx", set()))
    if not ctxs:
        ok = False
        print("  num_ctx NOT LOGGED on these rows - cannot verify context headroom")
    else:
        smallest = min(ctxs)
        print("  max prompt     : {} tokens  (num_ctx {})  headroom {} tokens".format(
            res["max_prompt"], ctxs if len(ctxs) > 1 else smallest,
            smallest - res["max_prompt"]))
        if res["ctx_violations"]:
            ok = False
            print("  CONTEXT OVERFLOW: {} rows at or above num_ctx - prompts were "
                  "TRUNCATED and those rows are invalid".format(len(res["ctx_violations"])))
            for k, p, n in res["ctx_violations"][:10]:
                print("      {}  prompt={} >= num_ctx={}".format(k, p, n))
        elif res["max_prompt"] >= 0.9 * smallest:
            print("  WARNING: max prompt is within 10% of num_ctx - headroom is thin")

    print()
    print("  provenance (must be one value each):")
    for fld in ("model", "quantization", "ollama_version", "seed", "num_predict", "num_ctx", "processor"):
        vals = res["stamps"].get(fld, set())
        flag = "" if len(vals) <= 1 else "   <- MIXED"
        if len(vals) > 1:
            ok = False
        print("    {:<16} {}{}".format(fld, sorted(vals), flag))

    print()
    print("  VERDICT: {}".format("COMPLETE" if ok else "INCOMPLETE - see above"))
    return ok


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--policies", default=",".join(POLICIES))
    ap.add_argument("--kinds", default=",".join(KINDS))
    ap.add_argument("--cuts", default=",".join(str(c) for c in DEFAULT_CUTS))
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--seed", type=int, default=20260920)
    ap.add_argument("--combos", type=int, default=5)
    ap.add_argument("--stratum", choices=["list", "prose"], default="list",
                    help="'prose' checks against the prose task set (interrupt/prose.py) "
                         "instead of the 300-task main grid. Without it a prose file reads "
                         "as 100% missing, because every prose task id is outside the list "
                         "grid.")
    ap.add_argument("-v", "--verbose", action="store_true")
    a = ap.parse_args(argv)

    if a.stratum == "prose":
        from .prose import generate_prose
        tasks = list(generate_prose())
    else:
        tasks = list(generate(a.seed, a.combos))
    if a.limit:
        tasks = tasks[:a.limit]
    kinds = [k.strip() for k in a.kinds.split(",")]
    cuts = [float(c) for c in a.cuts.split(",")]
    policies = [p.strip() for p in a.policies.split(",")]

    all_ok = True
    for path in a.files:
        res = check(path, tasks, kinds, cuts, policies)
        all_ok &= report(path, res, a.verbose)
        print()
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
