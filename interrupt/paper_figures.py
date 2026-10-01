"""
paper_figures.py -- the four figures that go in the paper.

Separate from figures.py, which is the exploratory tool: those are 12 inches wide and meant
for a screen, and scaling one into a 3.17-inch ACL column makes it unreadable. These are sized
for the column they will actually occupy, in vector PDF, with fonts chosen so the smallest
label is legible at print size.

Each figure carries a claim. None of them decorate:

    fig1_pareto        correctness against user-visible cost. The paper's picture: the
                       restart family sits top-right, the continue family bottom-left, and
                       continue-inline is the only point that is cheap AND better.
    fig2_step          pooled retraction bands. Flat, flat, jump -- partial retention buys
                       nothing.
    fig3_bycut         pass rate against interruption depth. Restart is flat; rewind
                       collapses; the gap between them is what depth costs.
    fig4_echo          prefix echo, list against prose, per policy. Re-emission happens in
                       both formats, so the mechanism is not a list artefact.

Every number is read from interrupt.canonical's population, the same one the tables use.

Run:  python -m interrupt.paper_figures
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .canonical import (CEILING, MODELS, POLICIES, PROSE_MODELS, bands, ci, population,
                        rate, by_cut)
from .echo import row_echo

# ACL geometry. A single column is 3.17in; a full-width figure spans 6.3in.
COL = 3.17
FULL = 6.30

# One stable colour and marker per policy, so a reader who learns the legend in Figure 1 can
# read Figures 3 and 4 without re-reading it.
STYLE = {
    "continue-turn":       ("#d62728", "o"),
    "continue-inline":     ("#ff7f0e", "D"),
    "continue-instructed": ("#bcbd22", "s"),
    "rewind-line":         ("#2ca02c", "^"),
    "rewind-half":         ("#17becf", "v"),
    "restart-merged":      ("#1f77b4", "P"),
    "restart-with-trace":  ("#9467bd", "X"),
}
SHORT = {
    "continue-turn": "cont-turn",
    "continue-inline": "cont-inline",
    "continue-instructed": "cont-instr",
    "rewind-line": "rew-line",
    "rewind-half": "rew-half",
    "restart-merged": "restart",
    "restart-with-trace": "restart+trace",
}

plt.rcParams.update({
    "font.size": 7,
    "axes.titlesize": 7.5,
    "axes.labelsize": 7,
    "xtick.labelsize": 6.5,
    "ytick.labelsize": 6.5,
    "legend.fontsize": 6,
    "axes.linewidth": 0.6,
    "xtick.major.width": 0.6,
    "ytick.major.width": 0.6,
    "lines.linewidth": 1.1,
    "figure.dpi": 200,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.01,
    "pdf.fonttype": 42,   # embed TrueType rather than Type 3; arXiv rejects some Type 3
    "ps.fonttype": 42,
})

OUT = "paper/figures"


def _save(fig, name):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name + ".pdf")
    fig.savefig(path)
    plt.close(fig)
    print("wrote", path)
    return path


# ------------------------------------------------------------------ Figure 1: Pareto

def fig1_pareto(store):
    """Correctness against words retracted, one panel per full-size model."""
    names = [n for n in ("qwen2.5:7b", "llama3.1:8b") if n in store]
    fig, axes = plt.subplots(1, len(names), figsize=(FULL, 2.35), sharey=False)
    if len(names) == 1:
        axes = [axes]
    for ax, name in zip(axes, names):
        rows = store[name]
        for p in POLICIES:
            cell = [r for r in rows if r["policy"] == p]
            if not cell:
                continue
            x = sum(r.get("retracted_words", 0) for r in cell) / len(cell)
            y = rate(cell, "passed")
            lo, hi = ci(cell, "passed")
            c, m = STYLE[p]
            ax.errorbar(x, y, yerr=[[y - lo], [hi - y]], fmt=m, color=c, markersize=4,
                        elinewidth=0.7, capsize=1.6, label=SHORT[p], zorder=3)
        ax.set_xlabel("words retracted from the screen")
        ax.set_title(name)
        ax.grid(alpha=0.25, linewidth=0.4)
        ax.set_axisbelow(True)
    axes[0].set_ylabel("pass rate, effective response (%)")
    axes[0].legend(loc="lower right", framealpha=0.92, ncol=2, handletextpad=0.3,
                   columnspacing=0.8, borderpad=0.3)
    fig.tight_layout(pad=0.3)
    return _save(fig, "fig1_pareto")


# ------------------------------------------------------------------ Figure 2: the step

def fig2_step(store):
    """Pooled retraction bands: flat, flat, jump."""
    names = [n for n in ("qwen2.5:7b", "llama3.1:8b") if n in store]
    fig, ax = plt.subplots(figsize=(COL, 2.05))
    labels = ["none\n$f=0$", "partial\n$0<f<.95$", "full\n$f\\geq.95$"]
    width = 0.36
    for i, name in enumerate(names):
        bd = bands(store[name])
        vals = [rate(v, "passed") for v in bd.values()]
        xs = [j + (i - 0.5) * width for j in range(3)]
        ax.bar(xs, vals, width=width, label=name,
               color=("#1f77b4" if i == 0 else "#d62728"), alpha=0.85, zorder=3)
        for x, v in zip(xs, vals):
            ax.annotate("{:.0f}".format(v), (x, v), textcoords="offset points",
                        xytext=(0, 1.5), ha="center", fontsize=5.8)
    ax.set_xticks(range(3))
    ax.set_xticklabels(labels)
    ax.set_ylabel("pass rate (%)")
    ax.set_xlabel("fraction of shown text actually retracted")
    ax.set_ylim(0, 105)
    ax.legend(loc="upper left", framealpha=0.92)
    ax.grid(axis="y", alpha=0.25, linewidth=0.4)
    ax.set_axisbelow(True)
    fig.tight_layout(pad=0.3)
    return _save(fig, "fig2_step")


# ------------------------------------------------------------------ Figure 3: by cut

def fig3_bycut(store, name="qwen2.5:7b"):
    """Pass rate against interruption depth: restart flat, rewind collapsing."""
    if name not in store:
        return None
    cuts, tbl = by_cut(store[name])
    fig, ax = plt.subplots(figsize=(COL, 2.1))
    for p in POLICIES:
        if p not in tbl:
            continue
        c, m = STYLE[p]
        ax.plot(cuts, tbl[p], marker=m, color=c, markersize=3.2, label=SHORT[p])
    ax.set_xticks(cuts)
    ax.set_xticklabels(["{:.0%}".format(c) for c in cuts])
    ax.set_xlabel("cut point (fraction already shown)")
    ax.set_ylabel("pass rate (%)")
    ax.set_title(name)
    ax.grid(alpha=0.25, linewidth=0.4)
    ax.set_axisbelow(True)
    ax.legend(loc="center left", bbox_to_anchor=(1.01, 0.5), framealpha=0.92,
              handletextpad=0.3, borderpad=0.3)
    fig.tight_layout(pad=0.3)
    return _save(fig, "fig3_bycut")


# ------------------------------------------------------------------ Figure 4: prefix echo

def fig4_echo(store, prose_store):
    """Prefix echo, list against prose: re-emission happens in both formats."""
    names = [n for n in ("qwen2.5:7b", "llama3.1:8b") if n in store and n in prose_store]
    fig, axes = plt.subplots(1, len(names), figsize=(FULL, 2.15), sharey=True)
    if len(names) == 1:
        axes = [axes]
    pols = [p for p in POLICIES]
    for ax, name in zip(axes, names):
        def mean_echo(rows, unit):
            out = []
            for p in pols:
                cell = [r for r in rows if r["policy"] == p]
                vals = [a for a, _ in (row_echo(r, unit) for r in cell) if a is not None]
                out.append(sum(vals) / len(vals) if vals else 0.0)
            return out
        lst = mean_echo(store[name], "item")
        pro = mean_echo(prose_store[name], "clause")
        ys = range(len(pols))
        h = 0.36
        ax.barh([y + h / 2 for y in ys], lst, height=h, label="list stratum",
                color="#1f77b4", alpha=0.85, zorder=3)
        ax.barh([y - h / 2 for y in ys], pro, height=h, label="prose stratum",
                color="#ff7f0e", alpha=0.85, zorder=3)
        ax.set_yticks(list(ys))
        ax.set_yticklabels([SHORT[p] for p in pols])
        ax.invert_yaxis()
        ax.set_xlabel("prefix echo")
        ax.set_title(name)
        ax.grid(axis="x", alpha=0.25, linewidth=0.4)
        ax.set_axisbelow(True)
    axes[0].legend(loc="lower right", framealpha=0.92)
    fig.tight_layout(pad=0.3)
    return _save(fig, "fig4_echo")


def main(argv=None):
    store, prose = {}, {}
    for name, paths in MODELS.items():
        try:
            rows, _ = population(paths)
            store[name] = rows
        except FileNotFoundError:
            print("  skip (missing):", name)
    for name, paths in PROSE_MODELS.items():
        try:
            rows, _ = population(paths)
            prose[name] = rows
        except FileNotFoundError:
            pass
    fig1_pareto(store)
    fig2_step(store)
    fig3_bycut(store)
    if prose:
        fig4_echo(store, prose)
    else:
        print("  skip fig4: no prose population")


if __name__ == "__main__":
    main()
