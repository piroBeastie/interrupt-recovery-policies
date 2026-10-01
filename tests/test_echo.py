"""
Tests for the prefix-echo measures, written before the numbers were reported.

These decide whether the mechanism section is general or list-scoped, so the measure itself
has to be pinned first. The properties that matter:

  * a verbatim restatement scores ~1.0 and independent text scores ~0.0, on BOTH units;
  * an empty prefix scores 0.0, because a restart cannot echo -- if that ever returned
    something else, every restart policy would look like it duplicated;
  * the n-gram measure is unit-agnostic, so a list and its prose paraphrase of the same
    echo are scored on the same scale.
"""
import pytest

from interrupt.echo import (echo_ngram, echo_unit, recover_prefix, row_echo,
                            word_limit_binding)


# ------------------------------------------------------------------ echo_ngram

def test_verbatim_restatement_scores_one():
    p = "alpha beta gamma delta epsilon zeta eta theta"
    assert echo_ngram(p, p) == 1.0


def test_independent_text_scores_zero():
    assert echo_ngram("alpha beta gamma delta epsilon",
                      "completely different words appear here now") == 0.0


def test_partial_echo_is_between():
    pre = "one two three four five six seven eight"
    cont = pre + " and then something entirely new arrives here"
    v = echo_ngram(pre, cont)
    assert 0.0 < v < 1.0


def test_case_and_spacing_do_not_hide_an_echo():
    pre = "Pack Your Bags And Check The Weather"
    cont = "pack   your bags  and check the weather"
    assert echo_ngram(pre, cont) == 1.0


def test_empty_prefix_scores_zero():
    """A restart has no prefix and therefore cannot echo."""
    assert echo_ngram("", "any continuation text at all here") == 0.0
    assert echo_ngram(None, "any continuation text at all here") == 0.0


def test_text_shorter_than_n_scores_zero_rather_than_one():
    assert echo_ngram("a b", "a b") == 0.0


# ------------------------------------------------------------------ echo_unit

def test_echo_unit_items():
    pre = "- alpha\n- beta\n"
    cont = "- alpha\n- beta\n- gamma\n"
    assert abs(echo_unit(pre, cont, "item") - 2 / 3) < 1e-9


def test_echo_unit_clauses():
    pre = "First point here. Second point here."
    cont = "First point here. Second point here. A third one."
    assert abs(echo_unit(pre, cont, "clause") - 2 / 3) < 1e-9


def test_echo_unit_zero_when_continuation_has_no_units():
    assert echo_unit("- alpha\n", "prose with no bullets", "item") == 0.0
    assert echo_unit("A clause here.", "no terminator", "clause") == 0.0


def test_echo_unit_empty_prefix_is_zero():
    assert echo_unit("", "- alpha\n- beta\n", "item") == 0.0


# ------------------------------------------------------------------ recover_prefix

def test_recover_prefix_splits_effective_correctly():
    row = {"effective": "PREFIX TEXT CONTINUATION TEXT", "continuation": "CONTINUATION TEXT"}
    assert recover_prefix(row) == "PREFIX TEXT "


def test_recover_prefix_returns_none_when_it_cannot():
    row = {"effective": "something", "continuation": "not a suffix of it"}
    assert recover_prefix(row) is None


def test_row_echo_handles_unrecoverable_rows():
    assert row_echo({"effective": "a", "continuation": "b"}, "clause") == (None, None)


# ------------------------------------------------------------------ word_limit_binding

def test_word_limit_binding_counts_and_exceedances():
    tasks = {"t1": {"interruptions": {"additive": {"active": [
        {"type": "word_limit", "max_words": 10}]}}}}
    rows = [
        {"task_id": "t1", "kind": "additive", "effective": " ".join(["w"] * 5)},
        {"task_id": "t1", "kind": "additive", "effective": " ".join(["w"] * 20)},
    ]
    have, exceed, med = word_limit_binding(rows, tasks)
    assert have == 2 and exceed == 1
    assert med in (0.5, 2.0)


def test_word_limit_binding_ignores_rows_without_a_limit():
    tasks = {"t1": {"interruptions": {"additive": {"active": [
        {"type": "forbidden_word", "word": "just"}]}}}}
    rows = [{"task_id": "t1", "kind": "additive", "effective": "anything"}]
    have, exceed, med = word_limit_binding(rows, tasks)
    assert have == 0 and exceed == 0


# ------------------------------------------------------------------ cross-stratum sanity

def test_the_two_measures_agree_on_a_clear_case():
    """A full restatement must read as an echo under both units, on the same scale."""
    lst_pre = "- alpha one\n- beta two\n- gamma three\n"
    lst_cont = lst_pre
    pro_pre = "Alpha one here. Beta two here. Gamma three here."
    pro_cont = pro_pre
    assert echo_unit(lst_pre, lst_cont, "item") == 1.0
    assert echo_unit(pro_pre, pro_cont, "clause") == 1.0
    assert echo_ngram(lst_pre, lst_cont) == 1.0
    assert echo_ngram(pro_pre, pro_cont) == 1.0
