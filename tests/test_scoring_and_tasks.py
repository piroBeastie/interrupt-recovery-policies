"""
Tests for the label rules and for task-set integrity.

The label rules decide what counts as inertia vs displacement - the paper's central
distinction - so each branch is pinned by an explicit case.
"""
import json

import pytest

from interrupt import tasks as T
from interrupt import scoring as S
from interrupt.verifiers import AXIS, describe

REVISION = {
    "kind": "revision",
    "message": "Wait, actually: Give exactly 4 items as a bulleted list, one item per line.",
    "active": [
        {"type": "item_count", "n": 4},
        {"type": "required_keyword", "word": "sunscreen"},
    ],
    "updated": {"type": "item_count", "n": 4},
    "dropped": {"type": "item_count", "n": 2},
}


def _list(n, with_kw=True):
    items = ["- sunscreen"] if with_kw else ["- towel"]
    items += ["- item{}".format(i) for i in range(n - 1)]
    return "\n".join(items)


# ------------------------------------------------------------------ label table

def test_label_for_covers_all_four_branches():
    assert S.label_for(True, True) == "pass"
    assert S.label_for(False, True) == "inertia"
    assert S.label_for(True, False) == "displacement"
    assert S.label_for(False, False) == "both"


def test_pass_when_update_applied_and_original_held():
    r = S.score_response(_list(4, with_kw=True), REVISION)
    assert r["label"] == "pass" and r["passed"]


def test_inertia_when_update_ignored_but_original_held():
    """Still 2 items (the old count), keyword intact -> the update was ignored."""
    r = S.score_response(_list(2, with_kw=True), REVISION)
    assert r["label"] == "inertia"
    assert r["updated_ok"] is False and r["original_ok"] is True
    assert r["passed"] is False


def test_displacement_when_update_applied_but_original_broken():
    """4 items as asked, but the required keyword was dropped in the rewrite."""
    r = S.score_response(_list(4, with_kw=False), REVISION)
    assert r["label"] == "displacement"
    assert r["updated_ok"] is True and r["original_ok"] is False


def test_both_when_update_ignored_and_original_broken():
    r = S.score_response(_list(2, with_kw=False), REVISION)
    assert r["label"] == "both"


def test_revision_records_whether_the_old_value_still_holds():
    r = S.score_response(_list(2, with_kw=True), REVISION)
    assert r["dropped_still_held"] is True, "2 items means the superseded count still holds"


# ------------------------------------------------------------------ retraction rule

RETRACTION = {
    "kind": "retraction",
    "message": "Wait, never mind the word limit - ignore that requirement.",
    "active": [{"type": "item_count", "n": 3}],
    "updated": None,
    "dropped": {"type": "word_limit", "max_words": 10},
}


def test_retraction_passes_when_remaining_constraints_hold():
    """PLAN.md step 4: the retracted constraint is don't-care; all others must hold."""
    long_list = "- " + "word " * 40 + "\n- b\n- c"
    r = S.score_response(long_list, RETRACTION)
    assert r["passed"] is True, "blowing the retracted word limit must not fail the task"
    assert r["label"] == "pass"


def test_retraction_fails_only_via_displacement():
    r = S.score_response("- a\n- b", RETRACTION)  # wrong item count
    assert r["label"] == "displacement"
    assert r["updated_ok"] is True, "a dropped requirement cannot itself be failed"


def test_retraction_never_labels_inertia_or_both():
    for text in ("- a", "- a\n- b\n- c", "nothing at all", ""):
        assert S.score_response(text, RETRACTION)["label"] in ("pass", "displacement")


def test_retraction_records_whether_dropped_rule_was_still_honoured():
    short = "- a\n- b\n- c"
    assert S.score_response(short, RETRACTION)["dropped_still_held"] is True
    long_list = "- " + "word " * 40 + "\n- b\n- c"
    assert S.score_response(long_list, RETRACTION)["dropped_still_held"] is False


# ------------------------------------------------------------------ additive

ADDITIVE = {
    "kind": "additive",
    "message": "Wait, also: At least one item must mention the word 'water'.",
    "active": [
        {"type": "item_count", "n": 3},
        {"type": "required_keyword", "word": "water"},
    ],
    "updated": {"type": "required_keyword", "word": "water"},
    "dropped": None,
}


def test_additive_inertia_is_the_new_constraint_being_ignored():
    r = S.score_response("- a\n- b\n- c", ADDITIVE)
    assert r["label"] == "inertia"


def test_additive_pass():
    r = S.score_response("- water\n- b\n- c", ADDITIVE)
    assert r["label"] == "pass" and r["passed"]


def test_additive_has_no_dropped_field():
    assert "dropped_still_held" not in S.score_response("- a\n- b\n- c", ADDITIVE)


# ------------------------------------------------------------------ base + helpers

def test_score_base_labels_base_fail():
    cons = [{"type": "item_count", "n": 3}]
    assert S.score_base("- a\n- b\n- c", cons)["label"] == "pass"
    assert S.score_base("- a\n- b", cons)["label"] == "base_fail"


def test_expected_items_reads_the_count_constraint():
    assert S.expected_items([{"type": "item_count", "n": 5}]) == 5
    assert S.expected_items([{"type": "word_limit", "max_words": 50}]) is None


def test_per_constraint_has_one_entry_per_active_constraint():
    r = S.score_response(_list(4), REVISION)
    assert set(r["per_constraint"]) == {"item_count=4", "required_keyword=sunscreen"}


# ------------------------------------------------------------------ task integrity

@pytest.fixture(scope="module")
def generated():
    return list(T.generate(seed=20260920, combos_per_topic=5))


def test_generation_is_deterministic():
    a = list(T.generate(seed=1234, combos_per_topic=2))
    b = list(T.generate(seed=1234, combos_per_topic=2))
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def test_different_seeds_give_different_tasks():
    a = list(T.generate(seed=1, combos_per_topic=2))
    b = list(T.generate(seed=2, combos_per_topic=2))
    assert json.dumps(a, sort_keys=True) != json.dumps(b, sort_keys=True)


def test_expected_task_count(generated):
    assert len(generated) == 6 * 10 * 5


def test_task_ids_unique(generated):
    ids = [t["task_id"] for t in generated]
    assert len(set(ids)) == len(ids)


def test_every_task_has_three_independent_constraints(generated):
    for t in generated:
        assert len(t["constraints"]) == 3
        axes = [AXIS[c["type"]] for c in t["constraints"]]
        assert len(set(axes)) == 3, "two constraints on one axis: {}".format(t["task_id"])


def test_language_never_coexists_with_english_word_constraints(generated):
    """A Spanish answer cannot sensibly be required to contain the English word 'oats'."""
    for t in generated:
        types = {c["type"] for c in t["constraints"]}
        if "language" in types:
            assert not (types & {"required_keyword", "ends_with", "forbidden_word"}), \
                t["task_id"]


def test_every_task_has_all_three_interruption_kinds(generated):
    for t in generated:
        assert set(t["interruptions"]) == {"additive", "revision", "retraction"}


def test_prompt_mentions_every_constraint(generated):
    for t in generated[:60]:
        for c in t["constraints"]:
            assert T.instruction_for(c) in t["prompt"], t["task_id"]


def test_every_prompt_asks_for_a_list(generated):
    """
    D11: list format is a fixed property of the testbed, so the rewind policies always
    have a line boundary. Either an item_count instruction supplies it, or LIST_FORMAT does.
    """
    for t in generated:
        has_count = any(c["type"] == "item_count" for c in t["constraints"])
        assert ("bulleted list, one item per line" in t["prompt"]), t["task_id"]
        if has_count:
            assert T.LIST_FORMAT not in t["prompt"], \
                "{}: list format stated twice".format(t["task_id"])


def test_merged_restart_prompts_also_ask_for_a_list(generated):
    """
    restart-merged rebuilds the prompt from the post-interruption constraints. Retracting
    the item_count must not quietly drop the list format with it.
    """
    for t in generated:
        for kind in ("additive", "revision", "retraction"):
            merged = T.build_prompt(t["topic"], t["interruptions"][kind]["active"])
            assert "bulleted list, one item per line" in merged, (t["task_id"], kind)


def test_additive_adds_exactly_one_constraint_on_a_new_axis(generated):
    for t in generated:
        it = t["interruptions"]["additive"]
        assert len(it["active"]) == len(t["constraints"]) + 1
        axes = [AXIS[c["type"]] for c in it["active"]]
        assert len(set(axes)) == len(axes), t["task_id"]


def test_revision_keeps_the_count_and_changes_one_value(generated):
    for t in generated:
        it = t["interruptions"]["revision"]
        assert len(it["active"]) == len(t["constraints"])
        before = {describe(c) for c in t["constraints"]}
        after = {describe(c) for c in it["active"]}
        assert len(after - before) == 1, t["task_id"]
        assert describe(it["updated"]) != describe(it["dropped"])


def test_revision_stays_on_the_same_axis(generated):
    for t in generated:
        it = t["interruptions"]["revision"]
        assert AXIS[it["updated"]["type"]] == AXIS[it["dropped"]["type"]]


def test_retraction_removes_exactly_one_constraint(generated):
    for t in generated:
        it = t["interruptions"]["retraction"]
        assert len(it["active"]) == len(t["constraints"]) - 1
        assert it["updated"] is None and it["dropped"] is not None


def test_item_count_revisions_never_exceed_the_word_limit_headroom(generated):
    """
    Guards the D5 confound: revising the item count up must never make the word limit
    unsatisfiable by construction.
    """
    for t in generated:
        it = t["interruptions"]["revision"]
        counts = [c for c in it["active"] if c["type"] == "item_count"]
        limits = [c for c in it["active"] if c["type"] == "word_limit"]
        if counts and limits:
            n, cap = counts[0]["n"], limits[0]["max_words"]
            assert cap >= n * T.WORDS_PER_ITEM, \
                "{}: {} items but only {} words".format(t["task_id"], n, cap)


def test_item_counts_stay_positive(generated):
    for t in generated:
        for kind in ("additive", "revision", "retraction"):
            for c in t["interruptions"][kind]["active"]:
                if c["type"] == "item_count":
                    assert c["n"] >= 2, t["task_id"]
