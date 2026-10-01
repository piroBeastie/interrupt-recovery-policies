"""
The test that would have caught the BOS defect.

Two earlier tests asserted what the llama raw template STRING looks like. They passed while
the template was wrong, because they asserted the wrong prefix -- they encoded the defect
rather than detecting it. A string test can only confirm that the template matches whatever
the test author believed it should be.

The property that actually matters is not a string. It is:

    tokenise the raw inline prompt and the chat-rendered continue-turn prompt for the SAME
    task, with the real tokenizer, and the first index at which they differ must be the
    splice point -- not token 0, and not anywhere before the prefix ends.

That is what "continue-inline differs from continue-turn in splice position alone" means
operationally, and it is checkable. Under it, a missing BOS shows up as divergence at index
0 on the first run, for either family, without anyone having to guess which special tokens a
family uses.

These tests need the GGUF tokenizer and are skipped when the model files are not present, so
the suite still runs on a machine without them. That is a real weakness -- the check only
fires where the models live -- and it is why the string guards in test_policies.py are kept
alongside rather than replaced.
"""
import json
import os

import pytest

from interrupt.policies import build, model_family
from interrupt.tasks import generate

# Several candidates per model: a rescored file when one exists, otherwise the raw pass.
# Naming exactly one path made the llama cases skip silently while its rescored file was
# being regenerated, which is the opposite of what a guard should do.
MODELS = [
    ("qwen2.5:7b-instruct-q4_K_M", [
        "results/qwen2.5_7b-instruct-q4_K_M_inline_rescored.jsonl",
        "results/qwen2.5_7b-instruct-q4_K_M_inline.jsonl"]),
    ("llama3.1:8b-instruct-q4_K_M", [
        "results/llama3.1_8b-instruct-q4_K_M_inline_rescored.jsonl",
        "results/llama3.1_8b-instruct-q4_K_M_inline.jsonl"]),
]

TASKS = {t["task_id"]: t for t in generate(20260920, 5)}


def _tokenizer_available(model):
    """
    Both prerequisites, not just one.

    These tests need the GGUF tokenizer AND a running Ollama, because the prompt builder
    asks Ollama for the model's own system prompt. Checking only the tokenizer meant that
    with Ollama stopped the tests ERRORED instead of skipping -- four red tests that said
    nothing about the code. A guard that misreports its own preconditions is worse than no
    guard.
    """
    try:
        from interrupt.tokens import default_system, tokenize
        tokenize(model, "probe")
        default_system(model)
        return True
    except Exception:
        return False


def _first_divergence(a, b):
    for i in range(min(len(a), len(b))):
        if a[i] != b[i]:
            return i
    return min(len(a), len(b))


def _one_row(paths):
    for path in paths:
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                r = json.loads(line)
                if r.get("kind") != "base" and r.get("policy") == "continue-inline":
                    return r
    return None


@pytest.mark.parametrize("model,rows", MODELS)
def test_raw_inline_diverges_only_at_the_splice_point(model, rows):
    """
    The raw prompt must share its whole leading run with what the server already cached.

    A divergence at index 0 is the BOS defect. A divergence anywhere inside the prefix means
    the raw template and the chat template disagree about the request itself, which would
    confound every figure for that policy on that model.
    """
    if not _tokenizer_available(model):
        pytest.skip("GGUF tokenizer unavailable for {}".format(model))
    row = _one_row(rows)
    if row is None:
        pytest.skip("no inline rows on disk for {}".format(model))

    from interrupt.tokens import cached_sequence, tokenize

    fam = model_family(model)
    t = TASKS[row["task_id"]]
    it = t["interruptions"][row["kind"]]
    pr = build("continue-inline", t, it, row.get("partial") or "", model=model)
    assert pr.raw_prompt is not None, "continue-inline must build a raw prompt"

    cached = cached_sequence(model, fam, t["prompt"], row.get("partial") or "")
    new = tokenize(model, pr.raw_prompt)
    i = _first_divergence(cached, new)

    assert i != 0, (
        "{}: raw prompt diverges from the cached sequence at token 0. "
        "cached[:4]={} raw[:4]={}. A leading special token is missing from RAW_TEMPLATES "
        "(this is how the llama <|begin_of_text|> defect presented).".format(
            model, cached[:4], new[:4]))

    assert i >= len(cached), (
        "{}: raw prompt diverges at index {} but the cached sequence is {} tokens. "
        "The two templates disagree inside the prefix, so continue-inline differs from "
        "continue-turn in more than splice position.".format(model, i, len(cached)))


@pytest.mark.parametrize("model,rows", MODELS)
def test_raw_inline_shares_almost_all_of_its_prompt_with_the_cache(model, rows):
    """
    A sanity bound on the same property, phrased the way the cost table reports it.

    Zero sharing is what exposed the defect: llama's cost table read prompt_kv == prompt_nc
    exactly, while qwen shared 106 of 123.4 tokens. Anything below half is a template fault,
    not a property of the policy.
    """
    if not _tokenizer_available(model):
        pytest.skip("GGUF tokenizer unavailable for {}".format(model))
    row = _one_row(rows)
    if row is None:
        pytest.skip("no inline rows on disk for {}".format(model))

    from interrupt.tokens import cached_sequence, tokenize

    fam = model_family(model)
    t = TASKS[row["task_id"]]
    it = t["interruptions"][row["kind"]]
    pr = build("continue-inline", t, it, row.get("partial") or "", model=model)
    cached = cached_sequence(model, fam, t["prompt"], row.get("partial") or "")
    new = tokenize(model, pr.raw_prompt)
    shared = _first_divergence(cached, new)

    assert shared > 0.5 * len(new), (
        "{}: only {} of {} raw prompt tokens are shared with the cache".format(
            model, shared, len(new)))
