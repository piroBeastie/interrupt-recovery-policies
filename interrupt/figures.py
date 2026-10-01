"""
figures.py - the plots PLAN.md Phase 3 asks for.

    Figure 1  Pareto: pass rate vs cost, one point per policy, with bootstrap 95% CIs.
              Two panels, because the two costs answer different questions and H1
              predicts they disagree:
                (a) user-visible cost  - words retracted from the screen
                (b) compute cost       - eval_count + prompt_eval_count, real model tokens
    Figure 2  pass rate vs cut point, one line per policy: does the best policy depend on
              how far into the response the interruption lands?
    Figure 3  realized retracted-fraction distribution per policy x cut (H2). Policy names
              imply a fraction; this shows what actually happened. Boxes, not means, because
              the claim under test is about dispersion.

Every figure is drawn for one model at a time and is written to figures/<model>/.
Run:  python -m interrupt.figures --canonical qwen2.5:7b

ALWAYS use --canonical. It draws on interrupt.canonical.population(), the same
population every table in the paper is computed from. Passing files positionally
plots a DIFFERENT population (no base-pass restriction, and --base-pass filters on
each row's own base_passed field, which disagrees between the main and inline
passes) -- that mismatch is why the first round of figures had to be thrown away.
"""
import argparse
import json
import os
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")  # headless: this runs on a machine whose GPU is busy
import matplotlib.pyplot as plt

from .policies import CANONICAL_ORDER, CEILING_POLICY, canon
from .summarize import KIND_ORDER, bootstrap_ci, load

# One stable colour per policy so every figure in the paper agrees.
COLOURS = {
    "continue-turn": "#d62728",
    "continue-inline": "#ff7f0e",
    "continue-instructed": "#bcbd22",
    "rewind-line": "#2ca02c",
    "rewind-half": "#17becf",
    "restart-merged": "#1f77b4",
    "restart-with-trace": "#9467bd",
}
MARKERS = {
    "continue-turn": "o", "continue-inline": "D", "continue-instructed": "s",
    "rewind-line": "^", "rewind-half": "v", "restart-merged": "*",
    "restart-with-trace": "P",
}


def interrupted(rows):
    out = []
    for r in rows:
        if r.get("kind") in KIND_ORDER:
            r = dict(r)
            r["policy"] = canon(r["policy"])
            out.append(r)
    return out


def policies_present(rows):
    seen = {r["policy"] for r in rows}
    return [p for p in CANONICAL_ORDER if p in seen]


def _rate_ci(rows, field):
    if not rows:
        return float("nan"), float("nan"), float("nan")
    rate = sum(1 for r in rows if r.get(field)) / len(rows)
    by_task = defaultdict(list)
    for r in rows:
        by_task[r["task_id"]].append(1 if r.get(field) else 0)
    lo, hi = bootstrap_ci(by_task)
    return rate, lo, hi


def token_cost(r):
    """Real compute: tokens generated plus tokens the prompt had to carry (H1)."""
    return r.get("regen_tokens", 0) + r.get("prompt_tokens", 0)


def retracted_fraction(r):
    """What fraction of the text on screen was actually taken back."""
    shown = r.get("shown_words") or 0
    if shown <= 0:
        return None
    return r.get("retracted_words", 0) / shown


# --------------------------------------------------------------------- figure 1

def figure1(rows, outdir, model, field="passed", label="effective response"):
    rows = interrupted(rows)
    pols = policies_present(rows)
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.2))

    for ax, costfn, xlabel in (
        (axes[0], lambda s: sum(r.get("retracted_words", 0) for r in s) / len(s),
         "mean words retracted from screen"),
        (axes[1], lambda s: sum(token_cost(r) for r in s) / len(s),
         "mean model tokens (eval + prompt_eval)"),
    ):
        for p in pols:
            sub = [r for r in rows if r["policy"] == p]
            if not sub:
                continue
            x = costfn(sub)
            rate, lo, hi = _rate_ci(sub, field)
            ax.errorbar(x, 100 * rate,
                        yerr=[[100 * (rate - lo)], [100 * (hi - rate)]],
                        fmt=MARKERS.get(p, "o"), markersize=11, capsize=4,
                        color=COLOURS.get(p, "#444"), label=p, linewidth=1.4)
        ax.set_xlabel(xlabel)
        ax.grid(alpha=0.25, linestyle=":")

    axes[0].set_ylabel("pass rate on the {} (%)".format(label))
    axes[0].set_title("(a) user-visible cost")
    axes[1].set_title("(b) compute cost")
    axes[1].legend(fontsize=8, loc="best", framealpha=0.9)
    fig.suptitle("Figure 1 - correctness vs cost   [{}]\n"
                 "up and left is better; bars are task-clustered bootstrap 95% CIs"
                 .format(model), fontsize=11)
    fig.tight_layout()
    path = os.path.join(outdir, "figure1_pareto.png")
    fig.savefig(path, dpi=160)
    plt.close(fig)
    return path


# --------------------------------------------------------------------- figure 2

def figure2(rows, outdir, model):
    rows = interrupted(rows)
    pols = policies_present(rows)
    cuts = sorted({r["cut"] for r in rows})
    fig, ax = plt.subplots(figsize=(7.6, 5.2))
    for p in pols:
        xs, ys, los, his = [], [], [], []
        for c in cuts:
            sub = [r for r in rows if r["policy"] == p and r["cut"] == c]
            if not sub:
                continue
            rate, lo, hi = _rate_ci(sub, "passed")
            xs.append(c)
            ys.append(100 * rate)
            los.append(100 * (rate - lo))
            his.append(100 * (hi - rate))
        if xs:
            ax.errorbar(xs, ys, yerr=[los, his], marker=MARKERS.get(p, "o"),
                        color=COLOURS.get(p, "#444"), label=p, capsize=3, linewidth=1.6)
    ax.set_xlabel("cut point (fraction of the base response already shown)")
    ax.set_ylabel("pass rate on the effective response (%)")
    ax.set_xticks(cuts)
    ax.grid(alpha=0.25, linestyle=":")
    ax.legend(fontsize=8)
    ax.set_title("Figure 2 - does the best policy depend on how far in you interrupt?\n[{}]"
                 .format(model), fontsize=11)
    fig.tight_layout()
    path = os.path.join(outdir, "figure2_by_cut.png")
    fig.savefig(path, dpi=160)
    plt.close(fig)
    return path


# --------------------------------------------------------------------- figure 3

def figure3(rows, outdir, model):
    """
    H2: the realized retracted fraction diverges from what the policy name implies,
    worst at early cuts. Boxes show the distribution; the dashed line is the fraction
    'rewind-half' would retract if its name were literal.
    """
    rows = interrupted(rows)
    pols = [p for p in policies_present(rows) if not p.startswith("restart")]
    cuts = sorted({r["cut"] for r in rows})
    if not pols or not cuts:
        return None

    fig, axes = plt.subplots(1, len(cuts), figsize=(4.2 * len(cuts), 5.0), sharey=True)
    if len(cuts) == 1:
        axes = [axes]

    for ax, c in zip(axes, cuts):
        data, labels, colours = [], [], []
        for p in pols:
            fr = [retracted_fraction(r) for r in rows
                  if r["policy"] == p and r["cut"] == c]
            fr = [f for f in fr if f is not None]
            if fr:
                data.append(fr)
                labels.append(p)
                colours.append(COLOURS.get(p, "#444"))
        if not data:
            continue
        bp = ax.boxplot(data, patch_artist=True, showmeans=True, widths=0.6)
        for patch, col in zip(bp["boxes"], colours):
            patch.set_facecolor(col)
            patch.set_alpha(0.55)
        ax.axhline(0.5, color="k", linestyle="--", linewidth=1, alpha=0.6)
        ax.set_xticklabels(labels, rotation=35, ha="right", fontsize=8)
        ax.set_title("cut = {:.0%}".format(c), fontsize=10)
        ax.grid(alpha=0.25, axis="y", linestyle=":")

    axes[0].set_ylabel("realized fraction of shown text retracted")
    fig.suptitle("Figure 3 - what the policies actually retract   [{}]\n"
                 "dashed line = a literal 'half'; names alone are misleading at early cuts"
                 .format(model), fontsize=11)
    fig.tight_layout()
    path = os.path.join(outdir, "figure3_retracted_fraction.png")
    fig.savefig(path, dpi=160)
    plt.close(fig)
    return path


def figure4(rows, outdir, model, nbins=10):
    """
    Figure 4 - the practical conclusion, and the visual form of H3's failure.

    Pools every interrupted generation across all policies and all cut points, bins them by
    how much of the shown text was ACTUALLY retracted, and plots the pass rate per bin. The
    policy labels are deliberately discarded: the question is whether correctness tracks
    retraction itself, independent of which policy produced it.

    If the pooled curve rises monotonically to the right, then on this model correctness is
    bought with retraction and nothing escapes that - which is H3's failure stated as a
    curve instead of a table.
    """
    rows = interrupted(rows)
    pts = []
    for r in rows:
        f = retracted_fraction(r)
        if f is not None:
            pts.append((min(1.0, f), 1 if r.get("passed") else 0, r["task_id"]))
    if not pts:
        return None

    edges = [i / nbins for i in range(nbins + 1)]
    xs, ys, los, his, ns = [], [], [], [], []
    for i in range(nbins):
        lo_e, hi_e = edges[i], edges[i + 1]
        sel = [p for p in pts if (lo_e <= p[0] < hi_e) or (i == nbins - 1 and p[0] == 1.0)]
        if len(sel) < 25:          # too few to plot honestly
            continue
        by_task = defaultdict(list)
        for f, ok, tid in sel:
            by_task[tid].append(ok)
        rate = sum(p[1] for p in sel) / len(sel)
        lo, hi = bootstrap_ci(by_task)
        xs.append((lo_e + hi_e) / 2)
        ys.append(100 * rate)
        los.append(100 * (rate - lo))
        his.append(100 * (hi - rate))
        ns.append(len(sel))

    fig, ax = plt.subplots(figsize=(7.8, 5.2))
    ax.errorbar(xs, ys, yerr=[los, his], marker="o", markersize=8, capsize=4,
                linewidth=2, color="#1f77b4", zorder=3)
    for x, y, n in zip(xs, ys, ns):
        ax.annotate("n={}".format(n), (x, y), textcoords="offset points",
                    xytext=(0, -16), ha="center", fontsize=7, color="#555")
    ax.set_xlabel("realized fraction of shown text retracted")
    ax.set_ylabel("pass rate on the effective response (%)")
    ax.set_xlim(-0.05, 1.05)
    ax.grid(alpha=0.25, linestyle=":")
    ax.set_title("Figure 4 - correctness is bought with retraction   [{}]\n"
                 "all policies and cut points pooled; bars are task-clustered "
                 "bootstrap 95% CIs".format(model), fontsize=11)
    fig.tight_layout()
    path = os.path.join(outdir, "figure4_pooled_retraction.png")
    fig.savefig(path, dpi=160)
    plt.close(fig)
    return path


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*",
                    help="result files; omit when using --canonical")
    ap.add_argument("--outdir", default="figures")
    ap.add_argument("--base-pass", action="store_true",
                    help="DEPRECATED: filters on each row's own base_passed field, which for "
                         "inline rows is the inline file's verdict. Use --canonical.")
    ap.add_argument("--canonical", metavar="MODEL",
                    help="draw on the canonical population for MODEL (a key of "
                         "canonical.MODELS), the same population every table in the paper "
                         "uses. Mutually exclusive with positional files.")
    a = ap.parse_args(argv)

    if a.canonical:
        # One population for tables and plots. Anything else has already cost us a round of
        # mutually inconsistent figures once.
        from .canonical import MODELS as CANON_MODELS, population
        if a.files:
            raise SystemExit("--canonical takes the model's files from canonical.MODELS; "
                             "do not also pass files positionally")
        if a.canonical not in CANON_MODELS:
            raise SystemExit("unknown model {!r}; known: {}".format(
                a.canonical, ", ".join(CANON_MODELS)))
        rows, _base = population(CANON_MODELS[a.canonical])
        model = a.canonical
        print("canonical population: {} interrupted rows, model {}".format(len(rows), model))
    else:
        if not a.files:
            raise SystemExit("pass result files, or --canonical MODEL")
        rows = load(a.files)
        if a.base_pass:
            rows = [r for r in rows if r.get("base_passed")]
        model = sorted({r.get("model", "?") for r in rows})[0]

    if not rows:
        raise SystemExit("no rows to plot")
    outdir = os.path.join(a.outdir, model.replace(":", "_").replace("/", "_"))
    os.makedirs(outdir, exist_ok=True)

    for p in (figure1(rows, outdir, model),
              figure2(rows, outdir, model),
              figure3(rows, outdir, model),
              figure4(rows, outdir, model)):
        if p:
            print("wrote", p)


if __name__ == "__main__":
    main()
