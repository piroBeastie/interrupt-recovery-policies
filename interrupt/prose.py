"""
prose.py -- the prose stratum, which exists to answer a stated limitation of the paper.

DECISIONS.md D11 made bulleted-list format a fixed property of the testbed, because on free
prose `rewind-line` kept nothing at all on 40% of responses and silently degenerated into an
unmerged restart. That fix bought well-defined rewind policies at the cost of a real
limitation: every result in the paper is about list-structured responses, and a referee is
entitled to ask whether the step at full retraction is an artefact of list formatting.

This module supplies the missing stratum. It takes D11's option (b) -- the one NOT chosen for
the main grid -- and defines the rewind unit as a SENTENCE rather than a line, so both rewind
policies are well defined on prose:

    rewind-line  ->  drop the trailing incomplete sentence
    rewind-half  ->  keep the first floor(n/2) COMPLETE sentences

The two strata are deliberately not pooled. They are reported side by side, because the rewind
policies mean different things in each, and averaging them would hide exactly the comparison
the stratum exists to make.

ON SENTENCE SPLITTING. D11 noted that sentence splitting is its own source of bugs, and that
is still true: `split_sentences` is a regex with an abbreviation guard, not a parser. Two
things keep the risk contained. First, a mis-split moves where a rewind lands but cannot
corrupt a verdict -- the verifiers read the final text and never see sentence boundaries.
Second, the realized retracted fraction is measured and reported for this stratum exactly as
it is for the list stratum, so a systematically bad split would show up as a distribution that
disagrees with the policy's name. Tests are in tests/test_prose.py and were written before any
prose generation ran.
"""
import random
import re

from .tasks import (DOMAINS, ENDS_WITH_POOL, FORBIDDEN_POOL, LANGUAGES,
                    describe, instruction_for, make_interruptions, _word_limit_for)

# The rewind unit is a COMPLETED CLAUSE, which is a full stop, question mark, exclamation
# mark -- or a semicolon.
#
# Semicolons are in the set because of pre-flight v4, not for elegance. Under an `ends_with`
# constraint the model writes the whole answer as one semicolon-chained run so the required
# phrase can sit at the end: 12 of 50 base responses contained no full stop at all, and all
# 12 carried `ends_with`. A semicolon separates independent clauses, so it is a legitimate
# place for a reader to have finished a unit, and treating it as one removes the last
# systematic source of "rewind kept nothing" without changing what is being measured.
#
# The lookbehind excludes abbreviations that would otherwise split mid-clause.
_ABBREV = r"(?<!\be\.g)(?<!\bi\.e)(?<!\bMr)(?<!\bMrs)(?<!\bMs)(?<!\bDr)(?<!\bSt)(?<!\bvs)(?<!\betc)"
_SENT_END = re.compile(_ABBREV + r"[.!?;]+(?=\s|$)")


def split_sentences(text):
    """
    Split into sentences, keeping terminal punctuation on the sentence it ends.

    Returns a list of (sentence_text, is_complete) pairs in order. A sentence is complete when
    it ends in terminal punctuation; trailing text without it is the sentence still being
    written, which is exactly what an interrupted generation leaves behind.
    """
    out = []
    pos = 0
    for m in _SENT_END.finditer(text):
        chunk = text[pos:m.end()]
        if chunk.strip():
            out.append((chunk, True))
        pos = m.end()
    tail = text[pos:]
    if tail.strip():
        out.append((tail, False))
    return out


def rewind_to_sentence(partial):
    """
    Drop the trailing incomplete sentence -- the prose analogue of rewind-line.

    Whitespace after the final terminal punctuation is dropped with the fragment, so the kept
    prefix ends at the punctuation and the continuation is joined cleanly.
    """
    sents = split_sentences(partial)
    complete = [s for s, ok in sents if ok]
    if not complete:
        return ""
    return "".join(complete).rstrip() + " "


def rewind_half_sentences(partial):
    """
    Keep the first floor(n/2) COMPLETE sentences -- the prose analogue of rewind-half.

    Mirrors the list definition exactly (DECISIONS.md D2): the trailing incomplete sentence is
    never counted, and with fewer than two complete sentences nothing is kept. That last case
    is a genuine restart and is reported as one via the realized retracted fraction, not hidden.
    """
    complete = [s for s, ok in split_sentences(partial) if ok]
    keep_n = len(complete) // 2
    if keep_n == 0:
        return ""
    return "".join(complete[:keep_n]).rstrip() + " "


# ----------------------------------------------------------------- prose task generation

# Prose answers have no items, so item_count cannot apply and is dropped from the pool. That
# is the one constraint-type difference between the strata, and it is forced by the format
# rather than chosen: the remaining five axes are identical to the main grid.
#
# THE SENTENCE COUNT IS PART OF THE FORMAT, NOT A CONSTRAINT -- exactly as bulleted-list
# format is in the main grid (D11). It is here because a pre-flight on 50 real qwen2.5:7b
# responses showed the first version of this prompt was unusable: asking for "plain prose
# sentences" produced a median of 30 words and ONE complete sentence, a comma-spliced run
# rather than a paragraph. With one sentence there is nothing to rewind to, and rewind-line
# kept nothing on 94-100% of cuts -- worse than the 40% that forced D11 in the first place.
# Naming a sentence range fixes that, and it is not scored, so it adds no constraint type.
#
# The full-stop clause is the second thing the pre-flight forced. With a sentence range but no
# punctuation instruction, 9 of 50 responses contained ZERO complete sentences, and every one
# of those carried a `case` constraint: told to "Capitalize The First Letter Of Every Word",
# the model produces a title-case run-on with no terminal punctuation at all. Since `case` is
# on 34 of 50 prose tasks, that interaction alone would have put a floor of ~32% under
# "rewind kept nothing" at every cut. Asking for full stops is compatible with both case modes
# and with `ends_with`, whose verifier strips trailing punctuation before comparing.
PROSE_FORMAT = ("Write 6 to 8 complete sentences of plain prose, each ending with a full "
                "stop. Do not use bullet points, numbering, or line breaks.")

# Eight sentences at roughly 20 words each, which is the same (n+2)-style headroom the main
# grid gives its word limits (D5): the limit must never be what makes a task unsatisfiable,
# because then a revision interruption could not be honoured at all.
PROSE_WORD_LIMIT = 200


def _prose_constraints(rng, keywords):
    """
    The main grid's pool minus three axes that prose cannot carry. Each exclusion is forced
    by a measurement, not chosen for convenience:

      item_count  undefined without items.

      case        MEASURED, and the reason this stratum needed three pre-flights. Told to
                  "Capitalize The First Letter Of Every Word" (or to write in lowercase),
                  qwen2.5:7b stops emitting terminal punctuation ALTOGETHER: on 50 base
                  responses, tasks carrying `case` had a median of 1 complete sentence and
                  13 of 34 had none at all, against a median of 6 and 2 of 16 without it.
                  Adding "each ending with a full stop" to the prompt did not fix it. With no
                  sentence boundaries there is nothing for a sentence-unit rewind to land on,
                  so `case` and this stratum's rewind unit are incompatible in practice.

      language    Dropped as a consequence rather than on its own evidence: it is
                  incompatible with all three English-lexis axes, so once `case` is gone a
                  language task cannot reach three constraints. Rather than let prose tasks
                  silently carry two constraints where list tasks carry three, the axis is
                  excluded and the asymmetry is stated.

    The cost is real and belongs in the limitations: the prose stratum tests four constraint
    types, not seven. It is scoped to the question it exists to answer -- whether the
    retraction step is an artefact of list formatting -- not to replicate the full matrix.
    """
    return {
        "required_keyword": {"type": "required_keyword", "word": rng.choice(keywords)},
        "ends_with": {"type": "ends_with", "phrase": rng.choice(ENDS_WITH_POOL)},
        "forbidden_word": {"type": "forbidden_word", "word": rng.choice(FORBIDDEN_POOL)},
        # Keyed to the requested sentence range rather than to an item count, so the limit
        # binds occasionally without ever conflicting with the format instruction.
        "length": {"type": "word_limit", "max_words": PROSE_WORD_LIMIT},
    }


PROSE_AXES = ["required_keyword", "ends_with", "forbidden_word", "length"]


def _pick_prose_axes(rng):
    """
    Three of the four available axes. Splitting required_keyword and ends_with into separate
    axes (the main grid samples one 'lexical_include' axis between them) keeps four distinct
    combinations available, so the stratum is not fifty copies of one constraint shape.
    """
    return rng.sample(PROSE_AXES, 3)


def prose_instruction_for(spec):
    """
    The prose wording of a constraint, where the list wording would name something prose does
    not have.

    `required_keyword` reads "At least one ITEM must mention ..." in the main grid. On a prose
    task that is both wrong and actively harmful: it names a unit the format forbids, and it
    invites the model to produce the very list the stratum exists to avoid. It reached 104
    generations of a live run before the generated appendix surfaced it; those rows are kept
    as results/prose_qwen2.5_7b_ABANDONED_item_wording.jsonl and were not resumed, because
    resuming would have mixed two prompt versions in one file.

    The verifier is unchanged -- it checks that the word appears in the response -- so this
    keeps PROJECT_RULES.md's rule that the instruction matches the verifier exactly.
    """
    if spec["type"] == "required_keyword":
        return "Your answer must mention the word '{}'.".format(spec["word"])
    return instruction_for(spec)


def build_prose_prompt(topic, constraints):
    # "Write a short explanation of {topic}" rather than the main grid's "Give me {topic}".
    # The topics are list-shaped noun phrases ("a packing list for a beach trip") and mixed
    # with how-to phrases ("how to plan a semester-long project"); this frame is grammatical
    # for both, where "what goes into {topic}" was not.
    parts = [PROSE_FORMAT] + [prose_instruction_for(c) for c in constraints]
    return "Write a short explanation of {}. ".format(topic) + " ".join(parts)


def generate_prose(seed=20260927, n_tasks=50):
    """
    Yield prose task dicts, shaped exactly like tasks.generate() so the runner, the verifiers
    and the scoring need no special case.

    The seed differs from the main grid's deliberately: these are additional tasks, not a
    re-draw of the existing ones, and using the same seed would invite the two sets to be
    confused for one another.

    `_rewind_unit` is the per-task hook policies.py reads to choose sentence units over line
    units. The main grid's tasks do not carry it and keep the line behaviour.
    """
    rng = random.Random(seed)
    topics = []
    for domain in sorted(DOMAINS):
        for topic, keywords in DOMAINS[domain]:
            topics.append((domain, topic, keywords))
    rng.shuffle(topics)

    tid = 0
    for domain, topic, keywords in topics:
        if tid >= n_tasks:
            break
        pool = _prose_constraints(rng, keywords)
        axes = _pick_prose_axes(rng)
        constraints = [pool[a] for a in axes]
        interruptions = make_interruptions(rng, constraints, pool, set(axes), keywords,
                                           phrase=prose_instruction_for)
        yield {
            "task_id": "p{:04d}".format(tid),
            "domain": domain,
            "topic": topic,
            "keywords": keywords,
            "stratum": "prose",
            "_rewind_unit": "sentence",
            "constraints": constraints,
            "prompt": build_prose_prompt(topic, constraints),
            "interruptions": interruptions,
        }
        tid += 1


if __name__ == "__main__":
    import argparse
    import json
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="prose_tasks.jsonl")
    ap.add_argument("--seed", type=int, default=20260927)
    ap.add_argument("--n", type=int, default=50)
    a = ap.parse_args()
    tasks = list(generate_prose(a.seed, a.n))
    with open(a.out, "w", encoding="utf-8") as fh:
        for t in tasks:
            fh.write(json.dumps(t, ensure_ascii=False) + "\n")
    print("wrote {} prose tasks to {}".format(len(tasks), a.out))
    from collections import Counter
    print("constraint mix:", Counter(
        c["type"] for t in tasks for c in t["constraints"]).most_common())
    print("domains:", Counter(t["domain"] for t in tasks).most_common())
