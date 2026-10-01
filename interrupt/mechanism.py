"""
mechanism.py - reviewer follow-ups on Figure 4.

Figure 4 showed a step, not a slope: pass rate is flat at ~30-39% from 0.0 to 0.85 realized
retraction, then jumps to ~90% at >=0.95. Two checks before that is claimable.

1. CONFOUND. High-retraction rows are disproportionately early-cut rows, and cut point has
   its own effect. A task-clustered logistic model with cut as a covariate asks whether
   retraction still carries the effect once cut is controlled.

2. MECHANISM. For the mid-retraction band (0.05-0.85), what is actually going wrong? If the
   failures there are duplication, then ANY kept prefix triggers a full re-emission, and H2
   and H3 are one finding rather than two: a visible partial makes the model start over, so
   anything short of full retraction produces duplicates.

    python -m interrupt.mechanism results/qwen2.5_7b-instruct-q4_K_M.jsonl
"""
import argparse
import re
from collections import Counter, defaultdict

from .summarize import KIND_ORDER, load, retracted_fraction
from .tasks import generate


def logistic_with_cut(rows, seed=0):
    """
    pass ~ retracted_fraction + cut, with task-clustered standard errors.

    Clustering on task matters: the six policies applied to one task share its difficulty,
    so treating rows as independent would understate the standard errors.
    """
    try:
        import numpy as np
        import statsmodels.api as sm
    except ImportError as e:
        print("  logistic model unavailable ({}); install statsmodels".format(e))
        return

    y, X, groups = [], [], []
    for r in rows:
        f = retracted_fraction(r)
        if f is None:
            continue
        y.append(1 if r.get("passed") else 0)
        X.append([min(1.0, f), float(r["cut"])])
        groups.append(r["task_id"])
    if not y:
        print("  no rows")
        return

    y = np.asarray(y, dtype=float)
    X = sm.add_constant(np.asarray(X, dtype=float))
    codes = {g: i for i, g in enumerate(sorted(set(groups)))}
    g = np.asarray([codes[x] for x in groups])

    model = sm.GLM(y, X, family=sm.families.Binomial())
    fit = model.fit(cov_type="cluster", cov_kwds={"groups": g})

    names = ["intercept", "retracted_fraction", "cut_point"]
    print("  n = {} rows, {} task clusters".format(len(y), len(codes)))
    print()
    print("  {:<22}{:>10}{:>10}{:>10}{:>22}".format(
        "term", "coef", "std err", "p", "odds ratio [95% CI]"))
    for i, nm in enumerate(names):
        c = fit.params[i]
        se = fit.bse[i]
        p = fit.pvalues[i]
        lo, hi = c - 1.96 * se, c + 1.96 * se
        import math
        print("  {:<22}{:>10.3f}{:>10.3f}{:>10.4f}{:>22}".format(
            nm, c, se, p,
            "{:.2f} [{:.2f}, {:.2f}]".format(math.exp(c), math.exp(lo), math.exp(hi))))
    print()
    print("  Reading: the retraction coefficient is the effect of going from retracting")
    print("  nothing to retracting everything, holding cut point fixed. If it stays large")
    print("  and significant, the Figure 4 step is not a repackaged cut-point effect.")


POLICY_FAMILY = {
    "continue-turn": "continue", "continue-inline": "continue",
    "continue-instructed": "continue",
    "rewind-line": "rewind", "rewind-half": "rewind",
    "restart-merged": "restart", "restart-with-trace": "restart",
}

_ITEM_LINE = re.compile(r"^[ \t]*(?:[-*•]|\d+[.)])[ \t]+(.+)$")


def repeated_line_fraction(text):
    """
    Fraction of list items that repeat an earlier item verbatim.

    This replaces the `n_items > expected_items` definition of duplication used elsewhere,
    which is unusable as a regression covariate: it is defined against an `item_count`
    constraint, so it is mechanically tied to the outcome on count-constrained rows and
    undefined (constant zero) on the rest — which made the design matrix singular.

    Counting repeated lines is independent of any constraint. It measures the thing the
    mechanism is actually about: the model re-emitting content it had already produced.
    """
    items = []
    for ln in (text or "").split("\n"):
        m = _ITEM_LINE.match(ln)
        if m:
            items.append(" ".join(m.group(1).lower().split()))
    if not items:
        return 0.0
    seen, repeats = set(), 0
    for it in items:
        if it in seen:
            repeats += 1
        seen.add(it)
    return repeats / len(items)


def logistic_full(rows, tasks, no_count_only=False, seed=0):
    """
    Reviewer request: refit with duplication and policy family alongside retraction, and
    report whether retraction survives.

    **Duplication is measured as the fraction of list items that repeat an earlier item
    verbatim**, not as `n_items > expected_items`. The latter is defined against an
    `item_count` constraint, so it both determines the outcome mechanically where such a
    constraint exists and is undefined where it does not. Repeated-line fraction is
    independent of every constraint and measures the mechanism directly.

    Policy family is coded continue / rewind / restart with `continue` as the reference
    level, so its coefficients read as "relative to keeping the partial".
    """
    try:
        import numpy as np
        import statsmodels.api as sm
    except ImportError as e:
        print("  unavailable ({}); install statsmodels".format(e))
        return

    sel = []
    for r in rows:
        t = tasks.get(r["task_id"])
        if t is None:
            continue
        active = t["interruptions"][r["kind"]]["active"]
        has_count = any(c["type"] == "item_count" for c in active)
        if no_count_only and has_count:
            continue
        f = retracted_fraction(r)
        if f is None:
            continue
        dup = repeated_line_fraction(r.get("effective") or "")
        fam = POLICY_FAMILY.get(r["policy"], "continue")
        sel.append((1 if r.get("passed") else 0,
                    [min(1.0, f), float(r["cut"]), dup,
                     1.0 if fam == "rewind" else 0.0,
                     1.0 if fam == "restart" else 0.0],
                    r["task_id"]))
    if len(sel) < 100:
        print("  too few rows ({}) for a stable fit".format(len(sel)))
        return

    y = np.asarray([s[0] for s in sel], dtype=float)
    X = sm.add_constant(np.asarray([s[1] for s in sel], dtype=float))
    codes = {g: i for i, g in enumerate(sorted({s[2] for s in sel}))}
    g = np.asarray([codes[s[2]] for s in sel])

    fit = sm.GLM(y, X, family=sm.families.Binomial()).fit(
        cov_type="cluster", cov_kwds={"groups": g})

    import math
    names = ["intercept", "retracted_fraction", "cut_point", "repeated_line_frac",
             "family=rewind", "family=restart"]
    label = ("rows with NO item_count constraint" if no_count_only
             else "all interrupted rows; duplication measured as repeated-line "
                  "fraction, independent of every constraint")
    print("  sample: {} rows, {} task clusters  [{}]".format(len(y), len(codes), label))
    print()
    print("  {:<22}{:>9}{:>9}{:>9}{:>22}".format(
        "term", "coef", "s.e.", "p", "odds ratio [95% CI]"))
    for i, nm in enumerate(names):
        c, se, p = fit.params[i], fit.bse[i], fit.pvalues[i]
        print("  {:<22}{:>9.3f}{:>9.3f}{:>9.4f}{:>22}".format(
            nm, c, se, p, "{:.2f} [{:.2f}, {:.2f}]".format(
                math.exp(c), math.exp(c - 1.96 * se), math.exp(c + 1.96 * se))))
    return fit


def mechanism_by_band(rows):
    """Failure modes and duplication in the mid-retraction band vs the two extremes."""
    bands = [
        ("none      (f = 0)", lambda f: f == 0),
        ("mid  (0.05-0.85)", lambda f: 0.05 <= f <= 0.85),
        ("full (>= 0.95)", lambda f: f >= 0.95),
    ]
    print()
    print("  {:<20}{:>8}{:>9}{:>10}{:>10}{:>9}{:>12}{:>12}".format(
        "retraction band", "n", "pass", "inertia", "displac", "both", "dup_rate", "mean_excess"))
    for name, pred in bands:
        sel = []
        for r in rows:
            f = retracted_fraction(r)
            if f is not None and pred(min(1.0, f)):
                sel.append(r)
        if not sel:
            continue
        c = Counter(r["label"] for r in sel)
        n = len(sel)
        withn = [r for r in sel if r.get("expected_items")]
        dup = [r for r in withn if r["n_items"] > r["expected_items"]]
        excess = [r["n_items"] - r["expected_items"] for r in withn]
        print("  {:<20}{:>8}{:>8.1f}%{:>9.1f}%{:>10.1f}%{:>8.1f}%{:>11.1f}%{:>12.2f}".format(
            name, n,
            100 * c["pass"] / n, 100 * c["inertia"] / n,
            100 * c["displacement"] / n, 100 * c["both"] / n,
            100 * len(dup) / len(withn) if withn else float("nan"),
            sum(excess) / len(excess) if excess else float("nan")))

    print()
    print("  If the mid band duplicates at nearly the same rate as the no-retraction band,")
    print("  then any surviving prefix triggers a full re-emission, and partial retraction")
    print("  cannot help: H2 and H3 are the same finding seen from two directions.")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--base-pass", action="store_true", default=True)
    a = ap.parse_args(argv)

    rows = [r for r in load(a.files) if r["kind"] in KIND_ORDER]
    if a.base_pass:
        rows = [r for r in rows if r.get("base_passed")]

    print("=" * 78)
    print("1. Does retraction survive controlling for cut point?")
    print("=" * 78)
    logistic_with_cut(rows)

    tasks = {t["task_id"]: t for t in generate(20260920, 5)}
    print()
    print("=" * 78)
    print("1b. Does it survive adding duplication and policy family?")
    print("=" * 78)
    logistic_full(rows, tasks, no_count_only=False)
    print()
    print("  --- restricted to rows with NO item_count constraint ---")
    print("  (on count-constrained rows, repeating a line changes the item count, so the")
    print("   two are entangled there; this subset isolates duplication's other effects)")
    logistic_full(rows, tasks, no_count_only=True)

    print()
    print("=" * 78)
    print("2. What fails in the middle? (mechanism)")
    print("=" * 78)
    mechanism_by_band(rows)


if __name__ == "__main__":
    main()
