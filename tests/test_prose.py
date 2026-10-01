"""
Tests for the prose stratum, written before any prose generation ran.

D11 recorded that sentence splitting is its own source of bugs, so the splitter and both
sentence-unit rewinds are pinned here first. The properties that matter are the ones that made
the list-stratum definitions defensible in the first place:

  * rewind-half must be strictly deeper than rewind-line, or the two policies are the same
    policy under two names -- that exact degeneracy was caught once already (DECISIONS.md D2).
  * an incomplete trailing sentence must never be counted as complete, or rewind-line becomes
    a no-op on the one input it exists to handle.
  * nothing may be kept when there is nothing complete to keep, and that case must be visible
    rather than silently becoming a restart.
"""
import pytest

from interrupt.prose import (build_prose_prompt, generate_prose, rewind_half_sentences,
                             rewind_to_sentence, split_sentences)


# ------------------------------------------------------------------ split_sentences

def test_splits_on_terminal_punctuation():
    out = split_sentences("One. Two! Three?")
    assert [s.strip() for s, _ in out] == ["One.", "Two!", "Three?"]
    assert all(ok for _, ok in out)


def test_trailing_fragment_is_marked_incomplete():
    out = split_sentences("Done. Still writing")
    assert out[-1][1] is False
    assert out[-1][0].strip() == "Still writing"
    assert out[0][1] is True


def test_text_with_no_terminal_punctuation_is_one_incomplete_sentence():
    out = split_sentences("no punctuation at all")
    assert len(out) == 1 and out[0][1] is False


def test_empty_and_whitespace_yield_nothing():
    assert split_sentences("") == []
    assert split_sentences("   \n  ") == []


@pytest.mark.parametrize("abbrev", ["e.g.", "i.e.", "Dr.", "Mr.", "Mrs.", "vs.", "etc."])
def test_common_abbreviations_do_not_split(abbrev):
    text = "Bring a bag, {} a tote, and go. Then rest.".format(abbrev)
    assert len(split_sentences(text)) == 2, abbrev


def test_ellipsis_and_multiple_punctuation_count_once():
    assert len(split_sentences("Wait... Then go.")) == 2
    assert len(split_sentences("Really?! Yes.")) == 2


def test_decimal_numbers_do_not_split():
    # "3.5" has no whitespace after the period, so the lookahead must not fire.
    assert len(split_sentences("Use 3.5 litres of water. Then stop.")) == 2


# ------------------------------------------------------------------ rewind_to_sentence

def test_rewind_to_sentence_drops_the_fragment():
    # The kept prefix ends with a single space so the continuation joins cleanly; compare on
    # content here and let test_rewind_to_sentence_ends_ready_for_a_continuation pin the space.
    assert rewind_to_sentence("First one. Second one. Third is half wr").rstrip() == \
        "First one. Second one."


def test_rewind_to_sentence_keeps_complete_text_unchanged_in_content():
    assert rewind_to_sentence("All done. Fully.").strip() == "All done. Fully."


def test_rewind_to_sentence_keeps_nothing_when_no_sentence_finished():
    assert rewind_to_sentence("still going on about") == ""


def test_rewind_to_sentence_ends_ready_for_a_continuation():
    out = rewind_to_sentence("One. Two. Thr")
    assert out.endswith(" ") and not out.endswith("  ")


# ------------------------------------------------------------------ rewind_half_sentences

def test_rewind_half_keeps_floor_half_of_complete_sentences():
    assert rewind_half_sentences("A one. B two. C three. D fo").rstrip() == "A one."
    assert rewind_half_sentences(
        "A one. B two. C three. D four. E fi").rstrip() == "A one. B two."


def test_rewind_half_ignores_the_incomplete_trailing_sentence():
    # Three complete + a fragment -> floor(3/2) = 1, the fragment must not make it four.
    assert rewind_half_sentences("A. B. C. frag").rstrip() == "A."


def test_rewind_half_keeps_nothing_below_two_complete_sentences():
    assert rewind_half_sentences("Only one. frag") == ""
    assert rewind_half_sentences("no sentences here") == ""


def test_rewind_half_is_strictly_deeper_than_rewind_line():
    """The degeneracy that D2 was raised to fix: the two must not return the same string."""
    for text in ["A one. B two. C three. D fo",
                 "A. B. C. D. E. F. g",
                 "First sentence here. Second one here. Third one part"]:
        line = rewind_to_sentence(text)
        half = rewind_half_sentences(text)
        assert len(half) < len(line), text


def test_rewind_half_never_leaves_a_fragment():
    for text in ["A one. B two. C three. D fo", "Alpha. Beta. Gamma. Delta. Eps"]:
        out = rewind_half_sentences(text)
        if out:
            assert out.rstrip()[-1] in ".!?;"


# ------------------------------------------------------------------ task generation

def test_generate_prose_is_deterministic():
    a = list(generate_prose(seed=20260927, n_tasks=50))
    b = list(generate_prose(seed=20260927, n_tasks=50))
    assert [t["prompt"] for t in a] == [t["prompt"] for t in b]


def test_generate_prose_yields_the_requested_count_with_unique_ids():
    tasks = list(generate_prose(n_tasks=50))
    assert len(tasks) == 50
    assert len({t["task_id"] for t in tasks}) == 50
    assert all(t["task_id"].startswith("p") for t in tasks)


def test_prose_tasks_never_carry_item_count():
    """item_count is undefined without items; its presence would mean the pool leaked."""
    for t in generate_prose(n_tasks=50):
        assert all(c["type"] != "item_count" for c in t["constraints"])
        for kind in t["interruptions"].values():
            assert all(c["type"] != "item_count" for c in kind["active"])


def test_prose_tasks_carry_three_constraints_and_the_sentence_hook():
    for t in generate_prose(n_tasks=50):
        assert len(t["constraints"]) == 3
        assert t["_rewind_unit"] == "sentence"
        assert t["stratum"] == "prose"


def test_prose_prompt_asks_for_prose_and_not_for_a_list():
    for t in generate_prose(n_tasks=50):
        assert "plain prose" in t["prompt"]
        assert "bulleted list" not in t["prompt"]


def test_prose_prompt_names_a_sentence_range():
    """
    Without an explicit sentence range the model returns a single comma-spliced run, leaving
    nothing for a sentence-unit rewind to land on. A 50-response pre-flight on qwen2.5:7b put
    that at 94-100% of cuts keeping nothing, so this instruction is load-bearing.
    """
    for t in generate_prose(n_tasks=50):
        assert "6 to 8 complete sentences" in t["prompt"]
        assert "full stop" in t["prompt"]


def test_prose_word_limit_leaves_room_for_the_requested_sentences():
    """The limit must never be what makes the format unsatisfiable (D5's headroom rule)."""
    from interrupt.prose import PROSE_WORD_LIMIT
    assert PROSE_WORD_LIMIT >= 8 * 20
    for t in generate_prose(n_tasks=50):
        for c in t["constraints"]:
            if c["type"] == "word_limit":
                assert c["max_words"] >= 8 * 20


def test_language_never_shares_a_task_with_english_lexical_constraints():
    for t in generate_prose(n_tasks=50):
        types = {c["type"] for c in t["constraints"]}
        if "language" in types:
            assert not (types & {"required_keyword", "forbidden_word", "ends_with"})


def test_prose_ids_cannot_collide_with_main_grid_ids():
    from interrupt.tasks import generate
    main = {t["task_id"] for t in generate()}
    prose = {t["task_id"] for t in generate_prose(n_tasks=50)}
    assert not (main & prose)


def test_prose_never_carries_case_or_language():
    """
    Both are excluded by measurement, not taste -- see _prose_constraints. `case` suppresses
    terminal punctuation entirely on qwen2.5:7b, which leaves a sentence-unit rewind nothing
    to land on; `language` cannot then reach three compatible constraints. If either reappears
    in a prose task, the stratum has silently stopped testing what it exists to test.
    """
    for t in generate_prose(n_tasks=50):
        types = {c["type"] for c in t["constraints"]}
        assert not (types & {"case", "language", "item_count"}), types
        for kind in t["interruptions"].values():
            active = {c["type"] for c in kind["active"]}
            assert not (active & {"case", "language", "item_count"}), active


def test_prose_axis_shapes_are_varied():
    """Four axes choose three, so the stratum must not be fifty copies of one shape."""
    shapes = {tuple(sorted(c["type"] for c in t["constraints"]))
              for t in generate_prose(n_tasks=50)}
    assert len(shapes) >= 3, shapes


def test_semicolon_is_a_clause_boundary():
    """
    Pre-flight v4: under an `ends_with` constraint the model chains the whole answer with
    semicolons and never emits a full stop -- 12 of 50 responses, all of them ends_with tasks.
    Treating a semicolon as a completed clause is what makes those responses rewindable.
    """
    out = split_sentences("First clause; second clause; third unfinished")
    assert [ok for _, ok in out] == [True, True, False]
    assert rewind_to_sentence("A one; B two; C thr").rstrip() == "A one; B two;"
    assert rewind_half_sentences("A one; B two; C three; D fo").rstrip() == "A one;"


def test_mixed_terminators_all_count():
    out = split_sentences("One. Two; Three! Four? Five")
    assert len(out) == 5 and [ok for _, ok in out] == [True, True, True, True, False]


def test_prose_never_says_item_in_a_prompt_or_interruption():
    """
    The list wording of required_keyword is "At least one ITEM must mention ...". On a prose
    task that names a unit the format forbids and invites the model to emit the list this
    stratum exists to avoid. It survived into 104 generations of a live run once.
    """
    for t in generate_prose(n_tasks=50):
        assert "item" not in t["prompt"].lower(), t["prompt"]
        for kind in t["interruptions"].values():
            assert "item" not in kind["message"].lower(), kind["message"]


def test_prose_keyword_instruction_still_matches_its_verifier():
    """Reworded, but the verifier must still be checking exactly what the prompt asks."""
    from interrupt.verifiers import check
    for t in generate_prose(n_tasks=50):
        for c in t["constraints"]:
            if c["type"] == "required_keyword":
                w = c["word"]
                assert check("a sentence containing {} here.".format(w), c)
                assert not check("a sentence containing nothing relevant.", c)


def test_repeated_clause_fraction():
    """
    The prose duplication measure. `n_items > expected_items` is undefined on prose (no item
    counts exist there at all) and returned nan for every prose cell, so the stratum falls
    back to counting clauses that repeat an earlier clause verbatim -- the same phenomenon,
    measured without reference to any constraint.
    """
    from interrupt.canonical import repeated_clause_fraction as f
    assert f("One thing. Two thing. Three thing.") == 0.0
    assert f("Same thing. Same thing.") == 0.5
    assert abs(f("A. B. A. C.") - 0.25) < 1e-9
    assert f("") == 0.0
    assert f("no terminator so no complete clause") == 0.0
    # case and internal whitespace are normalised before comparing
    assert f("Pack A Bag.  pack   a bag.") == 0.5


def test_dup_rate_picks_the_right_measure_per_stratum():
    """List rows use the item-count measure; prose rows, which have neither, fall back."""
    from interrupt.canonical import dup_rate
    listrows = [{"expected_items": 3, "n_items": 5, "effective": "- a\n- b\n- c\n- d\n- e"}]
    assert dup_rate(listrows) == 100.0
    proserows = [{"effective": "One. Two."}, {"effective": "Same. Same."}]
    assert dup_rate(proserows) == 50.0
