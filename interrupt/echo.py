"""
echo.py -- does the model re-emit text the user has already seen?

This exists to answer one question the paper cannot dodge. Our duplication measure is
`n_items > expected_items`, which is defined only where an item count exists. On the prose
stratum there are no item counts at all, so duplication was unmeasurable there -- and the
prose result (the retraction step goes flat, `continue-turn` reaching 90% on qwen) has two
readings with opposite consequences:

  (a) The model still re-emits the prose, but none of the four surviving constraint types can
      see a doubled response. Then the mechanism is general and prose merely lacks a
      constraint sensitive to it -- the paper's conditional claim confirmed under "otherwise".

  (b) The model does not re-emit prose. It restates lists and continues sentences. Then the
      mechanism is LIST-SCOPED and that section must say so.

Distinguishing them needs a duplication measure that works on both strata and depends on no
constraint. This module supplies two, deliberately:

  echo_ngram    fraction of the CONTINUATION's word n-grams that already appear in the
                PREFIX. Unit-agnostic, so list and prose rows are directly comparable. This
                is the primary instrument.

  echo_unit     fraction of the continuation's UNITS (list items, or prose clauses) that
                verbatim repeat a prefix unit. Closer to what a reader would call "it said
                that already", but needs a unit, so it is stratum-specific.

Both compare PREFIX against CONTINUATION -- text the user had already seen against text
generated after the interruption. That is the quantity the mechanism claim is about.
`repeated_line_fraction` in mechanism.py measures something different and weaker: repeats
WITHIN the final response, which cannot tell re-emission apart from a model that simply
repeats itself.

By construction a policy that retracts everything has an empty prefix and scores 0. That is
not an artefact to correct for; it is the measure agreeing that a restart cannot echo.
"""
import re

_WORD = re.compile(r"[^\W_]+", re.UNICODE)
_ITEM_LINE = re.compile(r"^\s*(?:[-*•]|\d+[.)])\s+(.*\S)\s*$")


def _words(text):
    return [w.lower() for w in _WORD.findall(text or "")]


def echo_ngram(prefix, continuation, n=5):
    """
    Fraction of the continuation's n-grams that already occur in the prefix.

    Word-level and case-insensitive, so formatting differences between a list and its
    restatement do not hide an echo. Returns 0.0 when either side is shorter than n -- too
    short to judge, and counting it as an echo would inflate every short continuation.
    """
    p, c = _words(prefix), _words(continuation)
    if len(p) < n or len(c) < n:
        return 0.0
    pset = {tuple(p[i:i + n]) for i in range(len(p) - n + 1)}
    grams = [tuple(c[i:i + n]) for i in range(len(c) - n + 1)]
    if not grams:
        return 0.0
    return sum(1 for g in grams if g in pset) / len(grams)


def _units(text, unit):
    if unit == "clause":
        from .prose import split_sentences
        return [" ".join(s.strip().lower().split())
                for s, ok in split_sentences(text or "") if ok and s.strip()]
    out = []
    for ln in (text or "").split("\n"):
        m = _ITEM_LINE.match(ln)
        if m:
            out.append(" ".join(m.group(1).lower().split()))
    return out


def echo_unit(prefix, continuation, unit):
    """
    Fraction of continuation units that verbatim repeat a prefix unit.

    `unit` is "item" for the list stratum and "clause" for the prose stratum. Returns 0.0
    when the continuation has no units of that kind -- there is nothing to have echoed.
    """
    p = set(_units(prefix, unit))
    c = _units(continuation, unit)
    if not c:
        return 0.0
    return sum(1 for u in c if u in p) / len(c)


def recover_prefix(row):
    """
    The text that survived the interruption, recovered from a stored row.

    `effective` is prefix + continuation (joined, with a newline inserted where the prefix did
    not end at a line break -- D6), so the prefix is `effective` minus the continuation
    suffix. Verified against the independently stored `prefix_words` count: on the qwen prose
    file this reconstruction matches for every row, and callers should keep checking rather
    than trusting it, because a join-rule change would break it silently.
    """
    eff = row.get("effective") or ""
    cont = row.get("continuation") or ""
    if cont and eff.endswith(cont):
        return eff[:len(eff) - len(cont)]
    return None


def row_echo(row, unit, n=5):
    """(echo_ngram, echo_unit) for a row, or (None, None) if the prefix cannot be recovered."""
    pre = recover_prefix(row)
    if pre is None:
        return None, None
    cont = row.get("continuation") or ""
    return echo_ngram(pre, cont, n), echo_unit(pre, cont, unit)


def word_limit_binding(rows, tasks):
    """
    How often a word_limit constraint is actually at risk of binding.

    Reported because a limit sized for a list may never bind on prose, which would explain a
    flat result without any claim about re-emission. Returns (n_rows_with_limit, n_exceeding,
    median_ratio_of_words_to_limit).
    """
    have = exceed = 0
    ratios = []
    for r in rows:
        t = tasks.get(r["task_id"])
        if t is None:
            continue
        lims = [c["max_words"] for c in t["interruptions"][r["kind"]]["active"]
                if c["type"] == "word_limit"]
        if not lims:
            continue
        lim = min(lims)
        nw = len(_words(r.get("effective") or ""))
        have += 1
        ratios.append(nw / lim if lim else 0.0)
        if nw > lim:
            exceed += 1
    ratios.sort()
    med = ratios[len(ratios) // 2] if ratios else float("nan")
    return have, exceed, med
