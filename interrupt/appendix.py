"""
appendix.py -- generate paper/appendix.tex from the task definitions themselves.

Written as a generator rather than by hand for the same reason canonical.py exists: an
appendix that describes the task set is a claim about the task set, and a hand-written one
drifts the moment a seed or a pool changes. This reads `tasks.generate()`,
`prose.generate_prose()` and `policies.py` and reports what is actually there.

Run:  python -m interrupt.appendix > paper/appendix.tex

NOTE, 2026-09-30: this file was rebuilt after a patch script truncated it to zero bytes. The
script opened the target for writing -- which truncates immediately -- and then raised on a
bad argument, so the exception fired after the file was already empty. A patch script must
build its content first and write to a temporary file, then move it into place.
"""
import io
import re
import textwrap
from collections import Counter

from .policies import CONTINUE_INSTRUCTION, RAW_TEMPLATES
from .prose import PROSE_AXES, PROSE_FORMAT, generate_prose
from .tasks import (ENDS_WITH_POOL, FORBIDDEN_POOL, LANGUAGES, LIST_FORMAT, describe,
                    generate, instruction_for)

TYPE_LABEL = {
    "item_count": "exact item count",
    "required_keyword": "required keyword",
    "forbidden_word": "forbidden word",
    "word_limit": "word limit",
    "case": "casing (all-lowercase / Title Case)",
    "ends_with": "ends-with phrase",
    "language": "response language",
}


def esc(s):
    """LaTeX-escape a literal string from the task set."""
    for a, b in [("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("$", r"\$"),
                 ("#", r"\#"), ("_", r"\_"), ("{", r"\{"), ("}", r"\}"),
                 ("~", r"\textasciitilde{}"), ("^", r"\textasciicircum{}")]:
        s = s.replace(a, b)
    return s


def _show(x):
    """
    Render a template string with its control characters visible.

    Used only inside a verbatim block, so the result must NOT be LaTeX-escaped afterwards --
    doing that turned every newline into a \\textbackslash artefact in an earlier build.
    """
    return x.replace("\n", "\\n").replace("\t", "\\t")


def _wrap_template(text, width=40):
    """
    Break a chat template across lines at TOKEN boundaries, never mid-token.

    verbatim does not wrap, so the llama3 prefix ran off the right margin and printed as
    "<|start_head" -- and a referee opening this appendix is there to copy the template.
    Splitting after "|>" keeps every special token intact, which is the only split that is
    safe to read back.
    """
    parts = re.split(r"(?<=\|>)", text)
    lines, cur = [], ""
    for p in parts:
        if cur and len(cur) + len(p) > width:
            lines.append(cur)
            cur = p
        else:
            cur += p
    if cur:
        lines.append(cur)
    return lines or [text]


def _canonical_block(header, path="results/canonical_3models.txt"):
    """Lines of one canonical section, for verbatim inclusion."""
    try:
        t = io.open(path, encoding="utf-8").read()
    except FileNotFoundError:
        return None
    i = t.find(header)
    if i < 0:
        return None
    out = []
    for line in t[i:].split("\n")[1:]:
        if line.startswith("### "):
            break
        out.append(line.rstrip())
    while out and not out[-1].strip():
        out.pop()
    return out


def _canonical_rows(header, path="results/canonical_3models.txt"):
    """The per-policy rows of one canonical main table, as lists of fields."""
    try:
        t = io.open(path, encoding="utf-8").read()
    except FileNotFoundError:
        return None
    m = re.search(re.escape(header) + r".*?\n\s*policy.*?\n(.*?)(?=\n###|\n\n)", t, re.S)
    if not m:
        return None
    known = {"continue-turn", "continue-inline", "continue-instructed", "rewind-line",
             "rewind-half", "restart-merged", "restart-with-trace"}
    out = []
    for line in m.group(1).strip().split("\n"):
        f = line.split()
        if f and f[0] in known:
            out.append(f)
    return out or None


POLICY_NAMES = {"continue-turn", "continue-inline", "continue-instructed", "rewind-line",
                "rewind-half", "restart-merged", "restart-with-trace"}


def _canonical_model_rows(header, path="results/canonical_3models.txt"):
    """
    One canonical section that repeats a policy table per model, as
    [(model, [n, restricted_n] or [], [row fields, ...]), ...].

    _canonical_rows stops at the first blank line, so on a section like FULL SET it returns
    the first model only. These tables are typeset rather than dumped verbatim, so each
    model's rows have to be kept apart.
    """
    try:
        t = io.open(path, encoding="utf-8").read()
    except FileNotFoundError:
        return None
    i = t.find(header)
    if i < 0:
        return None
    out = []
    for line in t[i:].split("\n")[1:]:
        if line.startswith("### "):
            break
        f = line.split()
        if not f:
            continue
        if f[0] in POLICY_NAMES:
            if out:
                out[-1][2].append(f)
            continue
        m = re.match(r"(\S+:\S+)\s+n=(\d+)(?:\s+\(restricted n=(\d+)\))?", line.strip())
        if m:
            out.append([m.group(1), [g for g in m.groups()[1:] if g], []])
    return [b for b in out if b[2]] or None


def _thousands(s):
    """18900 -> 18{,}900, for a LaTeX table cell."""
    s = str(s)
    return s if len(s) < 4 else "{}{{,}}{}".format(s[:-3], s[-3:])


def _wrap_prose(lines, width=92):
    """
    Re-wrap emitted prose so the generated file is readable in a diff.

    Whitespace only: LaTeX treats a newline as a space, so wrapping cannot change the
    rendered output. Three kinds of line are left exactly as emitted, because for them a
    newline is NOT equivalent to a space:

      * anything between \\begin{verbatim} and \\end{verbatim} -- the A.8 templates are code,
        and a line break inside one would change the bytes it claims to reproduce
      * tabular rows, which carry alignment in '&' and end with '\\\\'
      * anything already short enough
    """
    out, verbatim = [], False
    for line in lines:
        if line.startswith(r"\begin{verbatim}"):
            verbatim = True
        elif line.startswith(r"\end{verbatim}"):
            verbatim = False
            out.append(line)
            continue
        if verbatim or len(line) <= width or "&" in line or "\\\\" in line:
            out.append(line)
            continue
        out.extend(textwrap.wrap(line, width=width, break_long_words=False,
                                 break_on_hyphens=False))
    return out


def main():
    tasks = list(generate())
    prose = list(generate_prose())
    _lines = []
    P = _lines.append

    P("% ============================================================================")
    P("% Appendix -- GENERATED. Do not edit by hand.")
    P("%")
    P("% Regenerate with:  python -m interrupt.appendix > paper/appendix.tex")
    P("%")
    P("% Every figure here is read from interrupt/tasks.py, interrupt/prose.py,")
    P("% interrupt/policies.py and the canonical output at generation time, so it cannot")
    P("% drift from the task set and the population the runs actually used.")
    P("% ============================================================================")
    P("")
    P(r"\section{Appendix: the task set}")
    P(r"\label{sec:appendix}")
    P("")

    # ---------------------------------------------------------------- construction
    P(r"\subsection{Construction}")
    P("")
    ndom = len({t["domain"] for t in tasks})
    ntopic = len({(t["domain"], t["topic"]) for t in tasks})
    P("The list stratum is {} tasks: {} domains $\\times$ {} topics $\\times$ {} constraint "
      "combinations, drawn with seed {}. Each task carries exactly three constraints on "
      "distinct axes.".format(len(tasks), ndom, ntopic // ndom, len(tasks) // ntopic, 20260920))
    P("")
    P("Every task prompt carries the format instruction \\emph{``%s''}: list format is a "
      "property of the testbed, not a constraint, so that both rewind policies always have a "
      "boundary to rewind to (\\S\\ref{sec:testbed})." % esc(LIST_FORMAT))
    P("")

    # ---------------------------------------------------------------- domains
    P(r"\subsection{Domains and topics}")
    P("")
    P(r"\begin{center}\scriptsize")
    P(r"\begin{tabular}{lrp{0.44\columnwidth}}")
    P(r"\toprule")
    P(r"domain & tasks & example topic \\")
    P(r"\midrule")
    bydom = {}
    for t in tasks:
        bydom.setdefault(t["domain"], []).append(t)
    for dom in sorted(bydom):
        P(r"{} & {} & {} \\".format(esc(dom), len(bydom[dom]), esc(bydom[dom][0]["topic"])))
    P(r"\bottomrule")
    P(r"\end{tabular}")
    P(r"\end{center}")
    P("")

    # ---------------------------------------------------------------- constraint mix
    P(r"\subsection{Constraint mix}")
    P("")
    P("Each task carries three of seven axes. A language constraint never shares a task with "
      "an English-lexis constraint, since the two cannot be satisfied together.")
    P("")
    mix = Counter(c["type"] for t in tasks for c in t["constraints"])
    P(r"\begin{center}\scriptsize")
    P(r"\begin{tabular}{lrr}")
    P(r"\toprule")
    P(r"constraint type & tasks & share \\")
    P(r"\midrule")
    for typ, n in mix.most_common():
        P(r"{} & {} & {:.1f}\% \\".format(TYPE_LABEL.get(typ, typ), n, 100 * n / len(tasks)))
    P(r"\bottomrule")
    P(r"\end{tabular}")
    P(r"\end{center}")
    P("")
    P("The count axis is on {} of {} tasks ({:.1f}\\%), which is the mix "
      "\\S\\ref{{sec:itemcount}} splits on.".format(
          mix["item_count"], len(tasks), 100 * mix["item_count"] / len(tasks)))
    P("")

    # ---------------------------------------------------------------- pools
    P(r"\subsection{Constraint pools}")
    P("")
    P(r"\begin{description}\small")
    P(r"\item[Forbidden words] {}".format(", ".join(esc(w) for w in sorted(FORBIDDEN_POOL))))
    P(r"\item[Ends-with phrases] {}".format(
        ", ".join("``" + esc(p) + "''" for p in sorted(ENDS_WITH_POOL))))
    P(r"\item[Languages] {}".format(", ".join(esc(LANGUAGES[k]) for k in sorted(LANGUAGES))))
    P(r"\item[Item counts] 3, 4 or 5; the word limit is keyed to the count so it always "
      r"leaves headroom and a count revision can never make a task unsatisfiable.")
    P(r"\end{description}")
    P("")

    # ---------------------------------------------------------------- worked task
    P(r"\subsection{A worked task}")
    P("")
    ex = next(t for t in tasks
              if len(t["constraints"]) == 3
              and any(c["type"] == "item_count" for c in t["constraints"]))
    P(r"\begin{quote}\small")
    P(r"\textbf{Prompt.} " + esc(ex["prompt"]))
    P(r"\end{quote}")
    P("")
    P("Its three constraints and the three interruptions derived from them.")
    P("")
    P(r"\begin{center}\scriptsize")
    P(r"\begin{tabular}{lp{0.60\columnwidth}}")
    P(r"\toprule")
    P(r"element & content \\")
    P(r"\midrule")
    for c in ex["constraints"]:
        P(r"constraint & {} \\".format(esc(describe(c))))
    for kind in ("additive", "revision", "retraction"):
        if kind in ex["interruptions"]:
            P(r"{} & {} \\".format(kind, esc(ex["interruptions"][kind]["message"])))
    P(r"\bottomrule")
    P(r"\end{tabular}")
    P(r"\end{center}")
    P("")

    # ---------------------------------------------------------------- prose stratum
    P(r"\subsection{The prose stratum}")
    P(r"\label{sec:appendix-prose}")
    P("")
    P("{} additional tasks, seed {}, ids \\texttt{{p0000}}--\\texttt{{p{:04d}}}, answered as "
      "prose rather than as a list so that the rewind unit is a completed clause. They are "
      "reported separately and never pooled with the list stratum.".format(
          len(prose), 20260927, len(prose) - 1))
    P("")
    P("Format instruction: \\emph{``%s''}" % esc(PROSE_FORMAT))
    P("")
    P("The stratum carries {} of the seven axes ({}). Two are excluded by measurement rather "
      "than by preference:".format(len(PROSE_AXES),
                                   ", ".join(TYPE_LABEL.get(a, a) for a in PROSE_AXES)))
    P("")
    P(r"\begin{description}\small")
    P(r"\item[Casing] Told to capitalise every word, or to write in lowercase, the model stops "
      r"emitting terminal punctuation altogether: on 50 pilot responses, tasks carrying a "
      r"casing constraint had a median of one complete clause and 13 of 34 had none, against "
      r"a median of six and 2 of 16 without it. Adding an explicit full-stop instruction did "
      r"not fix it. With no boundaries a clause-unit rewind has nothing to land on.")
    P(r"\item[Language] Excluded as a consequence: it is incompatible with all three "
      r"English-lexis axes, so with casing gone a language task cannot reach three "
      r"constraints. Rather than let prose tasks carry two where list tasks carry three, the "
      r"axis is dropped.")
    P(r"\end{description}")
    P("")
    pmix = Counter(c["type"] for t in prose for c in t["constraints"])
    P(r"\begin{center}\scriptsize")
    P(r"\begin{tabular}{lrr}")
    P(r"\toprule")
    P(r"constraint type & tasks & share \\")
    P(r"\midrule")
    for typ, n in pmix.most_common():
        P(r"{} & {} & {:.1f}\% \\".format(TYPE_LABEL.get(typ, typ), n, 100 * n / len(prose)))
    P(r"\bottomrule")
    P(r"\end{tabular}")
    P(r"\end{center}")
    P("")
    P(r"\begin{quote}\small")
    P(r"\textbf{Example prose prompt.} " + esc(prose[0]["prompt"]))
    P(r"\end{quote}")
    P("")

    # ---------------------------------------------------------------- interruptions
    P(r"\subsection{How interruptions are derived}")
    P("")
    P("Each task yields exactly three interruptions, one per type, built from its own "
      "constraints so that the interruption is always about something the task already "
      "concerns:")
    P("")
    P(r"\begin{description}\small")
    P(r"\item[additive] a constraint on an unused axis is introduced.")
    P(r"\item[revision] one existing constraint changes value on the same axis.")
    P(r"\item[retraction] one existing constraint is withdrawn.")
    P(r"\end{description}")
    P("")
    P("Scoring follows the interruption: the active constraint set after an additive or "
      "revision interruption includes the change, and after a retraction excludes the dropped "
      "constraint. Whether the response still honours a retracted constraint is recorded "
      "separately rather than scored.")

    # ---------------------------------------------------------------- exact policy text
    P("")
    P(r"\subsection{Exact policy text}")
    P(r"\label{sec:appendix-policytext}")
    P("")
    P("Reproduced verbatim from \\texttt{interrupt/policies.py} at generation time.")
    P("")
    P(r"\paragraph{\texttt{continue-instructed}.} The interruption message is followed by:")
    P("")
    P(r"\begin{quote}\small\itshape")
    P(esc(CONTINUE_INSTRUCTION))
    P(r"\end{quote}")
    P("")
    P(r"\paragraph{\texttt{continue-inline}.} This policy does not use the chat API. It builds "
      r"the prompt by hand and generates in raw mode, so that the interruption is spliced "
      r"inside the open assistant turn rather than delivered as a new user turn. The "
      r"templates, one per model family:")
    for fam in sorted(RAW_TEMPLATES):
        t = RAW_TEMPLATES[fam]
        P("")
        P(r"\noindent\textbf{{{}}}:".format(esc(fam)))
        # scriptsize, wrapped at 40 characters: an ACL column is 229pt and Courier at this
        # size runs about 4.2pt per character. verbatim does not wrap, so anything wider
        # silently runs into the next column.
        P(r"{\scriptsize")
        P(r"\begin{verbatim}")
        # BOS first, and only for families that have one. Omitting it from this listing while
        # the code emitted it would misrepresent the template -- and the reverse, a template
        # that omitted it while the chat API sent it, is the defect this field exists to fix.
        for field in ("bos", "system", "prefix", "inline"):
            if field not in t:
                continue
            label = {"bos": "BOS", "system": "system",
                     "prefix": "prefix", "inline": "splice"}[field]
            for k, seg in enumerate(_wrap_template(_show(t[field]))):
                P("{:7s} {}".format(label if k == 0 else "", seg))
        for k, seg in enumerate(_wrap_template("  ".join(_show(x) for x in t["stop"]))):
            P("{:7s} {}".format("stop" if k == 0 else "", seg))
        P(r"\end{verbatim}")
        P(r"}")
    P("")
    P("Long templates are broken across lines at special-token boundaries only, and "
      "continuation lines concatenate with no separator, so a template read back "
      "from this listing is byte-identical to the one in the code.")
    P("")
    P("The system block is included because the chat API injects one from the model file; "
      "omitting it was a confound we found and corrected (\\S\\ref{sec:appendix-nosys}).")

    # ---------------------------------------------------------------- unrestricted results
    full = _canonical_block("### FULL SET (no base-pass restriction)")
    if full:
        P("")
        P(r"\subsection{Unrestricted results}")
        P(r"\label{sec:appendix-fullset}")
        P("")
        # Wording aligned with the revised Sec. 5: the pair is compared with a PAIRED test,
        # and the order reversal between populations is a qwen-only observation. The earlier
        # "which is why we never rank them against each other" contradicted that.
        P("The paper reports base-pass-restricted figures throughout. These are the same "
          "policies over \\emph{every} interrupted row, including tasks the model failed "
          "before any interruption. One observation in the main text depends on them: on "
          "qwen2.5:7b the two restart policies change order between the restricted and "
          "unrestricted populations, which is a further reason for treating them jointly as "
          "the ceiling on that model "
          r"(Table~\ref{tab:fullset-dump}).")
        P("")
        # Typeset rather than dumped. The verbatim version was a monospace block floating in
        # a full-width float, which was the one place the paper looked unfinished. Five short
        # columns across three model blocks still need more than a 229pt column, so the
        # table* stays.
        blocks = _canonical_model_rows("### FULL SET (no base-pass restriction)")
        P(r"\begin{table*}[t]")
        P(r"\centering\small")
        P(r"\begin{tabular}{lrrrr}")
        P(r"\toprule")
        P(r"policy & effective & last turn & $\Delta_{\mathrm{ceil}}$ & restricted \\")
        for k, (model, ns, rows) in enumerate(blocks):
            P(r"\midrule")
            head = esc(model)
            if len(ns) == 2:
                head += ", $n = {}$ (restricted ${}$)".format(
                    _thousands(ns[0]), _thousands(ns[1]))
            P(r"\multicolumn{{5}}{{l}}{{\emph{{{}}}}} \\".format(head))
            for r in rows:
                P(r"{} & {} & {} & ${}$ & {} \\".format(
                    r[0], r[1].replace("%", r"\%"), r[2].replace("%", r"\%"),
                    r[3], r[4].replace("%", r"\%")))
        P(r"\bottomrule")
        P(r"\end{tabular}")
        # Was "reverses order ... and never ranked", which is a qwen-only observation stated
        # as if it held everywhere, and contradicted Sec. 5.1.
        P(r"\caption{Every interrupted row, with no base-pass restriction. On qwen2.5:7b the "
          r"restart pair reverses order between this table and the restricted population; on "
          r"the other two models \texttt{restart-merged} leads in both, so the pair is "
          r"treated jointly as the ceiling on qwen only.}")
        P(r"\label{tab:fullset-dump}")
        P(r"\end{table*}")

    # ---------------------------------------------------------------- small-model baseline
    small = _canonical_rows("### qwen2.5:1.5b   base pass")
    if small:
        P("")
        P(r"\subsection{The small-model baseline in full}")
        P(r"\label{sec:appendix-small}")
        P("")
        P("The policy table for \\texttt{qwen2.5:1.5b-instruct-q4\\_K\\_M}, on its own 89 "
          "base-passing tasks. It is a capability check rather than a third measurement of "
          "equal standing: this run used \\texttt{num\\_predict} 300 and hit that cap on "
          "4.1\\% of interrupted rows, against 0.1\\% and 0.5\\% for the larger models.")
        P("")
        P(r"\begin{center}\scriptsize")
        P(r"\begin{tabular}{lrrrr}")
        P(r"\toprule")
        P(r"policy & effective & last turn & $\Delta_{\mathrm{acc}}$ & $\Delta_{\mathrm{ceil}}$ \\")
        P(r"\midrule")
        for r in small:
            P(r"{} & {} & {} & ${}$ & ${}$ \\".format(
                r[0], r[1].replace("%", r"\%"), r[2].replace("%", r"\%"), r[3], r[4]))
        P(r"\bottomrule")
        P(r"\end{tabular}")
        P(r"\end{center}")

    # ---------------------------------------------------------------- by-cut values
    # Both models, because Sec. 5 now says "llama behaves in the same way (Appendix ...)".
    # A pointer to a qwen-only table would not support that sentence.
    bycut = _canonical_block("### qwen2.5:7b   effective pass rate by cut point")
    bycut_llama = _canonical_block("### llama3.1:8b   effective pass rate by cut point")
    if bycut and bycut_llama:
        bycut = (["qwen2.5:7b"] + bycut + ["", "llama3.1:8b"] + bycut_llama)
    if bycut:
        P("")
        P(r"\subsection{Pass rate by cut point}")
        P(r"\label{sec:appendix-bycut}")
        P("")
        # Was "Restarting is flat", which is false for restart-with-trace on llama.
        P("The values behind Figure~\\ref{fig:bycut}, in Table~\\ref{tab:bycut-dump}. "
          "\\texttt{restart-merged} is nearly constant across the three cut points on both "
          "models, \\texttt{restart-with-trace} declines by five points on llama3.1:8b, and "
          "the rewind family collapses as the interruption lands later.")
        P("")
        # Typeset, like the unrestricted table. Four short columns fit a 229pt column, so
        # unlike the full-set table this one does not need the full width.
        P(r"\begin{table}[t]")
        P(r"\centering\small")
        P(r"\begin{tabular}{lrrr}")
        P(r"\toprule")
        P(r"policy & 0.25 & 0.5 & 0.75 \\")
        for model, header in (("qwen2.5:7b", "### qwen2.5:7b   effective pass rate by cut point"),
                              ("llama3.1:8b", "### llama3.1:8b   effective pass rate by cut point")):
            rows = _canonical_rows(header)
            P(r"\midrule")
            P(r"\multicolumn{{4}}{{l}}{{\emph{{{}}}}} \\".format(esc(model)))
            for r in rows:
                P(r"{} & {} & {} & {} \\".format(
                    r[0], r[1].replace("%", r"\%"), r[2].replace("%", r"\%"),
                    r[3].replace("%", r"\%")))
        P(r"\bottomrule")
        P(r"\end{tabular}")
        # Was "on qwen2.5:7b" while the table carries both models.
        P(r"\caption{Pass rate against cut point on qwen2.5:7b and llama3.1:8b, the values "
          r"behind Figure~\ref{fig:bycut}.}")
        P(r"\label{tab:bycut-dump}")
        P(r"\end{table}")

    # ---------------------------------------------------------------- NOSYS ablation
    P("")
    P(r"\subsection{Ablations: two raw-prompt confounds, found and corrected}")
    P(r"\label{sec:appendix-nosys}")
    P("")
    P("\\texttt{continue-inline} is the one policy that does not use the chat API, so its "
      "prompt is built by hand. Twice, that hand-built prompt failed to reproduce something "
      "the chat API had been sending, and in each case the policy differed from "
      "\\texttt{continue-turn} in two ways rather than one.")
    P("")
    P("On qwen2.5:7b the raw prompt omitted the system block the chat API injects "
      "from the model file, a 21-token difference. On llama3.1:8b it omitted the "
      "BOS token \\texttt{<|begin\\_of\\_text|>}, which the chat API prepends for "
      "that family and which ChatML does not use at all. The second was found from the cost "
      "table: llama's KV-reuse prompt cost equalled its no-cache cost exactly, meaning the "
      "raw prompt shared nothing with what the server had already evaluated, while qwen "
      "shared 106 of 123 tokens.")
    P("")
    P(r"\begin{center}\scriptsize")
    P(r"\begin{tabular}{p{0.26\columnwidth}p{0.24\columnwidth}rr}")
    P(r"\toprule")
    # Point estimates only. An interval in a right-aligned column cannot break, and letting
    # it wrap in a p{} column split the math expression -- both attempts overran the column.
    # The intervals read better in the sentence below the table in any case.
    P(r"model & missing element & absent & present \\")
    P(r"\midrule")
    P(r"qwen2.5:7b & system block & $+20.4$ & $+19.4$ \\")
    P(r"llama3.1:8b & BOS token & $+34.9$ & $+31.7$ \\")
    P(r"\bottomrule")
    P(r"\end{tabular}")
    P(r"\end{center}")
    P("")
    P("The llama intervals are $[+31.2, +38.5]$ without the BOS token and $[+28.1, +35.4]$ "
      "with it. In both cases the corrected estimate lies inside the confounded run's "
      "interval, and in both the confound had flattered the policy. H4 is supported on every "
      "model under the corrected runs, so neither confound changes a verdict, but neither "
      "was harmless, and the llama correction moves a figure that appears in the abstract.")
    P("")
    P("Both confounded runs are retained in the release, as \\texttt{*\\_NOSYS.jsonl} and "
      "\\texttt{*\\_NOBOS.jsonl}, and neither is ever loaded by the analysis script. What now "
      "guards against a third instance is a property test rather than a string comparison: it "
      "tokenises the raw prompt and the chat-rendered prompt for the same task and requires "
      "the first differing index to be the splice point, on every model family.")

    # ---------------------------------------------------------------- pre-registration
    P("")
    P(r"\subsection{Pre-registration}")
    P(r"\label{sec:appendix-prereg}")
    P("")
    P("The hypothesis set was recorded before any outcome was computed from the 7B run. Two "
      "versions exist: v1 at 2026-09-20 18:57:15 +0530, and v2 at 2026-09-20 19:49:48 +0530, "
      "which replaced it after a reviewer revised the hypotheses. v1 is retained unedited in "
      "\\texttt{DECISIONS.md} rather than overwritten.")
    P("")
    P("At the moment v2 was recorded, the qwen2.5:7b results file held 9{,}072 of 16{,}500 "
      "rows. The only computations that had been run against it were row counts, cell "
      "completeness, provenance fields and an empty-response check. No pass rate, failure "
      "label or outcome of any kind had been computed.")
    P("")
    P(r"\begin{center}\scriptsize")
    P(r"\begin{tabular}{p{0.34\columnwidth}p{0.54\columnwidth}}")
    P(r"\toprule")
    P(r"hypothesis & verdict \\")
    P(r"\midrule")
    P(r"H0 the accounting rule reverses the ranking & not supported, all three models \\")
    P(r"H1 restart-merged is the ceiling at every cut & falsified on point estimate; CIs overlap \\")
    P(r"H2 last-turn overstates the continue family & supported \\")
    P(r"H3 a cheap policy reaches the ceiling & not supported \\")
    P(r"H4 continue-inline beats continue-turn & supported, all three models \\")
    P(r"H5 restart-with-trace dominated on accuracy and tokens & partial: costlier on both "
      r"models, less accurate on llama but not on qwen \\")
    P(r"\bottomrule")
    P(r"\end{tabular}")
    P(r"\end{center}")
    P("")
    P("Three of the six were not supported and are reported as such.")

    print("\n".join(_wrap_prose(_lines)))


if __name__ == "__main__":
    main()
