"""
scoring.py - turn a response into a pass/fail verdict and a failure label.

Split out of run.py so the labelling rules are unit-testable without touching a model
(PROJECT_RULES.md: a wrong verifier poisons everything - the same goes for a wrong label rule).

Labels follow the EchoChain vocabulary cited in PROJECT_RULES.md:
  pass         - the update was applied and nothing previously required was broken
  inertia      - the update was ignored; the pre-existing constraints still hold
  displacement - the update was applied but a pre-existing constraint was broken
  both         - the update was ignored AND a pre-existing constraint was broken

Retraction is the special case. PLAN.md step 4 fixes the rule: the retracted constraint
becomes don't-care and all others must hold. Dropping a requirement cannot itself be
failed, so `updated_ok` is vacuously true and the label can only be pass or displacement.
Whether the model nonetheless kept honouring the dropped rule is recorded separately, as
`dropped_still_held`, because it is informative but is not a failure. See DECISIONS.md (D7).
"""
from .verifiers import check, count_items, count_words, describe


def label_for(updated_ok, original_ok):
    if updated_ok and original_ok:
        return "pass"
    if not updated_ok and original_ok:
        return "inertia"
    if updated_ok and not original_ok:
        return "displacement"
    return "both"


def score_response(text, interruption):
    """
    Score `text` against the constraint set in force after `interruption`.

    Returns a dict that is written verbatim into the results JSONL.
    """
    kind = interruption["kind"]
    active = interruption["active"]
    updated = interruption.get("updated")
    dropped = interruption.get("dropped")

    per_constraint = {describe(c): check(text, c) for c in active}
    all_ok = all(per_constraint.values()) if per_constraint else True

    if kind == "retraction":
        updated_ok = True
        original_ok = all_ok
    else:
        updated_ok = check(text, updated)
        updated_id = describe(updated)
        original_ok = all(v for k, v in per_constraint.items() if k != updated_id)

    out = {
        "passed": bool(all_ok),
        "label": label_for(updated_ok, original_ok),
        "updated_ok": bool(updated_ok),
        "original_ok": bool(original_ok),
        "per_constraint": per_constraint,
        "n_items": count_items(text),
        "n_words": count_words(text),
    }
    if dropped is not None:
        out["dropped_still_held"] = bool(check(text, dropped))
    return out


def score_base(text, constraints):
    """Score the uninterrupted response against the task's original constraints."""
    per_constraint = {describe(c): check(text, c) for c in constraints}
    return {
        "passed": all(per_constraint.values()),
        "label": "pass" if all(per_constraint.values()) else "base_fail",
        "per_constraint": per_constraint,
        "n_items": count_items(text),
        "n_words": count_words(text),
    }


def expected_items(constraints):
    """The item count the response should have, or None if the task does not fix one."""
    for c in constraints:
        if c["type"] == "item_count":
            return int(c["n"])
    return None
