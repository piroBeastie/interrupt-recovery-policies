"""
Tests for text surgery and the six policies. These decide what the user is deemed to have
received, so an error here silently changes every pass rate.
"""
import pytest

from interrupt import policies as P

TASK = {
    "task_id": "t0000",
    "topic": "a packing list for a beach trip",
    "prompt": "Give me a packing list for a beach trip. Give exactly 3 items as a bulleted "
              "list, one item per line.",
    "interruptions": {},
}

INTERRUPTION = {
    "kind": "revision",
    "message": "Wait, actually: Give exactly 5 items as a bulleted list, one item per line.",
    "active": [{"type": "item_count", "n": 5}],
    "updated": {"type": "item_count", "n": 5},
    "dropped": {"type": "item_count", "n": 3},
}

PARTIAL = "- Sunscreen\n- Towel\n- Flip"


# ------------------------------------------------------------------ cutting

def test_cut_at_fraction_preserves_newlines_and_spacing():
    text = "- one\n- two\n- three\n- four"
    assert P.cut_at_fraction(text, 0.5) == "- one\n- two"


def test_cut_at_fraction_bounds():
    text = "a b c d e f g h"
    assert P.cut_at_fraction(text, 0.0) == "a", "a cut always keeps at least one word"
    assert P.cut_at_fraction(text, 1.0) == text
    assert P.cut_at_fraction("", 0.5) == ""


def test_cut_at_fraction_is_a_prefix():
    text = "- Sunscreen\n- Towel\n- Flip Flops\n- Hat"
    for frac in (0.1, 0.25, 0.5, 0.75, 0.9):
        assert text.startswith(P.cut_at_fraction(text, frac))


def test_count_words_counts_whitespace_tokens():
    assert P.count_words("- one\n- two") == 4  # markers count here; verifiers.py differs
    assert P.count_words("") == 0


# ------------------------------------------------------------------ rewinding

def test_rewind_to_line_drops_trailing_partial_line():
    assert P.rewind_to_line("- Sunscreen\n- Towel\n- Flip") == "- Sunscreen\n- Towel\n"


def test_rewind_to_line_on_single_line_keeps_nothing():
    assert P.rewind_to_line("- Sunscr") == ""


def test_rewind_half_keeps_half_the_complete_items():
    """D2: keep floor(n/2) of the items that were finished."""
    assert P.rewind_half("- A\n- B\n- C") == "- A\n"          # 2 complete -> keep 1
    assert P.rewind_half("- A\n- B\n- C\n- D\n- E") == "- A\n- B\n"  # 4 complete -> keep 2
    assert P.rewind_half("- A\n- B\n- C\n- D\n") == "- A\n- B\n"     # 4 complete -> keep 2


def test_rewind_half_is_strictly_deeper_than_rewind_line():
    """
    The bug this replaces: the old 'item' mode returned exactly what rewind-line returns,
    so two of the six policies were the same policy under different names.
    """
    for partial in ("- A\n- B\n- C",
                    "- A\n- B\n- C\n- D\n- E",
                    "- Sunscreen\n- Towel\n- Flip"):
        half, line = P.rewind_half(partial), P.rewind_to_line(partial)
        assert half != line, "rewind-half collapsed onto rewind-line on {!r}".format(partial)
        assert len(half) < len(line), "rewind-half must rewind further"


def test_rewind_half_always_ends_at_a_line_boundary():
    """The whole point of D2: never leave a half-written item on screen."""
    for partial in ("- A\n- B\n- C", "- A\n- B\n- C\n- D\n- Eee", "1. one\n2. two\n3. thr"):
        kept = P.rewind_half(partial)
        assert kept == "" or kept.endswith("\n")


def test_rewind_half_keeps_nothing_when_there_is_no_complete_item():
    assert P.rewind_half("just prose here") == ""
    assert P.rewind_half("- Sunscr") == ""
    assert P.rewind_half("") == ""


def test_rewind_half_words_mode_is_the_superseded_definition():
    """Kept only so the smoke run that exposed the fragment problem stays reproducible."""
    assert P.rewind_half("a b c d", mode="words") == "a b"


# ------------------------------------------------------------------ joining

def test_join_effective_inserts_newline_when_prefix_is_mid_line():
    assert P.join_effective("- Towel", "- Hat") == "- Towel\n- Hat"


def test_join_effective_does_not_double_newline():
    assert P.join_effective("- Towel\n", "- Hat") == "- Towel\n- Hat"
    assert P.join_effective("- Towel", "\n- Hat") == "- Towel\n- Hat"


def test_join_effective_with_empty_prefix_is_identity():
    assert P.join_effective("", "- Hat") == "- Hat"


# ------------------------------------------------------------------ policies

def test_all_six_policies_build():
    for pol in P.POLICIES:
        r = P.build(pol, TASK, INTERRUPTION, PARTIAL)
        assert r.messages and r.messages[-1]["role"] == "user"
        assert r.retracted_words >= 0


def test_continue_keeps_everything_and_retracts_nothing():
    r = P.build("continue", TASK, INTERRUPTION, PARTIAL)
    assert r.prefix == PARTIAL
    assert r.retracted_words == 0
    assert [m["role"] for m in r.messages] == ["user", "assistant", "user"]
    assert r.messages[1]["content"] == PARTIAL


def test_continue_instructed_adds_the_instruction_and_nothing_else():
    a = P.build("continue", TASK, INTERRUPTION, PARTIAL)
    b = P.build("continue-instructed", TASK, INTERRUPTION, PARTIAL)
    assert b.prefix == a.prefix and b.retracted_words == a.retracted_words
    assert b.messages[-1]["content"].startswith(a.messages[-1]["content"])
    assert P.CONTINUE_INSTRUCTION in b.messages[-1]["content"]


def test_rewind_line_retracts_the_trailing_fragment():
    r = P.build("rewind-line", TASK, INTERRUPTION, PARTIAL)
    assert r.prefix == "- Sunscreen\n- Towel\n"
    # "- Flip" is two whitespace tokens: the bullet marker and the word.
    assert r.retracted_words == 2


def test_the_two_word_counters_are_deliberately_different():
    """
    policies.count_words counts every whitespace token, including bullet markers: it
    measures stream position and retraction cost, and must agree with cut_at_fraction.

    verifiers.count_words ignores bare markers: it measures the word count a human would
    check a word limit against.

    Both are correct for their own job. This test exists so the difference stays a
    documented choice rather than drifting into a silent bug. See DECISIONS.md (D4).
    """
    from interrupt import verifiers as V
    text = "- one\n- two"
    assert P.count_words(text) == 4
    assert V.count_words(text) == 2


def test_rewind_half_retracts_more_than_rewind_line():
    line = P.build("rewind-line", TASK, INTERRUPTION, PARTIAL)
    half = P.build("rewind-half", TASK, INTERRUPTION, PARTIAL)
    assert half.retracted_words > line.retracted_words, \
        "rewind-half must sit strictly further along the cost axis than rewind-line"


def test_rewind_policies_never_leave_a_fragment_on_screen():
    """
    Regression guard for D11. rewind-half by word count left a mid-item fragment on 100%
    of smoke runs, which is what made it score worse while retracting less.
    """
    for partial in ("- A\n- B\n- C", "- A\n- B\n- C\n- D\n- Eee"):
        for pol in ("rewind-line", "rewind-half"):
            kept = P.build(pol, TASK, INTERRUPTION, partial).prefix
            assert kept == "" or kept.endswith("\n"), (pol, partial)


def test_restart_policies_discard_everything():
    for pol in ("restart-merged", "restart-with-trace"):
        r = P.build(pol, TASK, INTERRUPTION, PARTIAL)
        assert r.discarded is True
        assert r.prefix == ""
        assert r.kept_words == 0
        assert r.retracted_words == P.count_words(PARTIAL)
        assert len(r.messages) == 1


def test_restart_merged_asks_for_the_updated_constraints():
    r = P.build("restart-merged", TASK, INTERRUPTION, PARTIAL)
    body = r.messages[0]["content"]
    assert "exactly 5 items" in body, "the merged request carries the post-interruption rules"
    assert PARTIAL not in body, "restart-merged must not leak the discarded draft"


def test_restart_with_trace_includes_the_discarded_draft():
    r = P.build("restart-with-trace", TASK, INTERRUPTION, PARTIAL)
    body = r.messages[0]["content"]
    assert PARTIAL in body
    assert "exactly 5 items" in body


def test_retraction_interruption_builds_for_every_policy():
    retraction = {
        "kind": "retraction",
        "message": "Wait, never mind the word limit - ignore that requirement.",
        "active": [{"type": "item_count", "n": 3}],
        "updated": None,
        "dropped": {"type": "word_limit", "max_words": 60},
    }
    for pol in P.POLICIES:
        r = P.build(pol, TASK, retraction, PARTIAL)
        assert r.messages


def test_unknown_policy_raises():
    with pytest.raises(ValueError):
        P.build("teleport", TASK, INTERRUPTION, PARTIAL)


# ------------------------------------------------------------------ continue-inline (H3)

def test_continue_inline_is_not_in_the_default_grid():
    """
    It must be run explicitly. If it leaked into POLICIES, a resumed run would change
    shape mid-experiment and every already-written key would stop matching.
    """
    assert "continue-inline" not in P.POLICIES
    assert "continue-inline" in P.ALL_POLICIES


def test_continue_inline_leaves_the_assistant_turn_open():
    """The whole point: no closing token after the partial, so generation resumes inside it."""
    r = P.build("continue-inline", TASK, INTERRUPTION, PARTIAL, model="qwen2.5:7b-instruct-q4_K_M")
    assert r.raw_prompt is not None
    assert not r.raw_prompt.rstrip().endswith("<|im_end|>")
    assert r.messages == [], "continue-inline bypasses /api/chat entirely"


def test_continue_inline_splices_the_injection_after_the_partial():
    r = P.build("continue-inline", TASK, INTERRUPTION, PARTIAL, model="qwen2.5:7b-instruct-q4_K_M")
    p = r.raw_prompt
    assert PARTIAL in p
    assert "exactly 5 items" in p, "the interruption text must be present"
    assert p.index(PARTIAL) < p.index("exactly 5 items"), "injection comes after the partial"


def test_continue_inline_marker_names_no_speaker():
    """
    Gate finding: a marker that names a speaker ("[user interrupts: ...]") reads as a turn
    boundary and makes the model restart the list - 67% resume vs 92% for a bare
    parenthetical. The marker must stay speaker-free or the policy collapses into
    continue-turn.
    """
    r = P.build("continue-inline", TASK, INTERRUPTION, PARTIAL, model="qwen2.5:7b-instruct-q4_K_M")
    tail = r.raw_prompt[len(r.raw_prompt) - 120:]
    assert "user" not in tail.lower(), "marker must not name a speaker"
    assert "(" in tail and ")" in tail, "marker is a bare parenthetical"


def test_continue_inline_adds_no_instruction():
    """
    It must differ from continue-turn ONLY in where the text is spliced. Any 'do not repeat'
    cue would confound H4 with the continue-instructed effect.
    """
    r = P.build("continue-inline", TASK, INTERRUPTION, PARTIAL, model="qwen2.5:7b-instruct-q4_K_M")
    low = r.raw_prompt.lower()
    for banned in ("do not repeat", "continue from", "already written", "continuing from"):
        assert banned not in low, "inline must not carry an instruction: " + banned


def test_continue_inline_reproduces_the_system_block():
    """
    REGRESSION. The first implementation omitted the system prompt that /api/chat injects
    from the model file, so continue-inline differed from continue-turn in TWO ways -- splice
    position AND a missing 21-token system prompt -- and shared almost no prefix with the
    cached state (1 token vs 45), which also made its KV-reuse cost wrong.

    Checked against an explicit system string so the test needs no server.
    """
    p = P.build_inline_prompt("qwen2.5:7b-instruct-q4_K_M", "REQ", "- A\n- B", "INJ",
                              system="SYSTEM PROMPT HERE")
    assert p.startswith("<|im_start|>system\nSYSTEM PROMPT HERE<|im_end|>\n"), \
        "raw prompt must open with the system block"
    assert p.index("SYSTEM PROMPT HERE") < p.index("REQ") < p.index("- A") < p.index("INJ")

    # BOS first, then the system block. These two assertions previously expected the system
    # block at position 0, which encoded the missing-BOS defect rather than catching it.
    l = P.build_inline_prompt("llama3.1:8b-instruct-q4_K_M", "REQ", "- A", "INJ",
                              system="SYS")
    assert l.startswith(
        "<|begin_of_text|><|start_header_id|>system<|end_header_id|>\n\nSYS<|eot_id|>")


def test_continue_inline_omits_system_block_when_model_has_none():
    """llama3.1 ships no default system prompt; an empty string must add no block."""
    p = P.build_inline_prompt("llama3.1:8b-instruct-q4_K_M", "REQ", "- A", "INJ", system="")
    assert p.startswith("<|begin_of_text|><|start_header_id|>user<|end_header_id|>")
    assert "<|start_header_id|>system<|end_header_id|>" not in p


def test_continue_inline_retracts_nothing():
    r = P.build("continue-inline", TASK, INTERRUPTION, PARTIAL, model="qwen2.5:7b-instruct-q4_K_M")
    assert r.retracted_words == 0
    assert r.prefix == PARTIAL
    assert r.discarded is False


def test_continue_inline_uses_the_right_template_per_family():
    q = P.build("continue-inline", TASK, INTERRUPTION, PARTIAL,
                model="qwen2.5:7b-instruct-q4_K_M").raw_prompt
    l = P.build("continue-inline", TASK, INTERRUPTION, PARTIAL,
                model="llama3.1:8b-instruct-q4_K_M").raw_prompt
    assert "<|im_start|>assistant" in q and "<|start_header_id|>" not in q
    assert "<|start_header_id|>assistant<|end_header_id|>" in l and "<|im_start|>" not in l


def test_continue_inline_refuses_an_unregistered_model():
    """Guessing a template for unknown weights would silently corrupt every row."""
    with pytest.raises(ValueError):
        P.build("continue-inline", TASK, INTERRUPTION, PARTIAL, model="mistral:7b")


def test_continue_inline_needs_a_model():
    with pytest.raises(ValueError):
        P.build("continue-inline", TASK, INTERRUPTION, PARTIAL)


def test_continue_inline_carries_stop_tokens():
    r = P.build("continue-inline", TASK, INTERRUPTION, PARTIAL, model="qwen2.5:7b-instruct-q4_K_M")
    assert "<|im_end|>" in r.stop, "raw mode must stop at the turn end or it runs on"


def test_policy_alias_maps_legacy_name():
    assert P.canon("continue") == "continue-turn"
    assert P.canon("restart-merged") == "restart-merged"
    assert P.CEILING_POLICY == "restart-merged"


def test_raw_inline_prompt_matches_the_chat_prefix_for_every_family():
    """
    The raw inline prompt must share its entire leading run with the chat-rendered prompt,
    diverging only where the interruption is spliced.

    On llama3 it did not: the chat API prepends <|begin_of_text|> and the raw template
    omitted it, so the two diverged at token 0 and continue-inline differed from
    continue-turn in splice position AND a missing BOS. The llama cost table showed it as
    prompt_kv == prompt_nc, zero cache sharing. The earlier BOS check passed because it ran
    on ChatML, which has no BOS -- so this test covers BOTH families deliberately.

    Checked on the rendered STRINGS rather than tokens, so it needs no model files.
    """
    from interrupt.policies import RAW_TEMPLATES, build_inline_prompt

    for family, model in (("chatml", "qwen2.5:7b-instruct-q4_K_M"),
                          ("llama3", "llama3.1:8b-instruct-q4_K_M")):
        t = RAW_TEMPLATES[family]
        system = "SYSTEM PROMPT"
        raw = build_inline_prompt(model, "REQUEST", "PARTIAL", "INJECTION", system=system)

        # what the chat API would have sent for the same request
        if family == "chatml":
            chat = ("<|im_start|>system\n{}<|im_end|>\n".format(system)
                    + "<|im_start|>user\nREQUEST<|im_end|>\n<|im_start|>assistant\n")
        else:
            chat = ("<|begin_of_text|>"
                    + "<|start_header_id|>system<|end_header_id|>\n\n{}<|eot_id|>".format(system)
                    + "<|start_header_id|>user<|end_header_id|>\n\nREQUEST<|eot_id|>"
                      "<|start_header_id|>assistant<|end_header_id|>\n\n")

        assert raw.startswith(chat), (
            "{}: raw inline prompt does not start with the chat prefix.\n"
            "  raw  starts: {!r}\n  chat starts: {!r}".format(family, raw[:80], chat[:80]))


def test_llama3_raw_template_carries_bos():
    """A direct guard on the token that was missing, so a template edit cannot drop it."""
    from interrupt.policies import RAW_TEMPLATES
    assert RAW_TEMPLATES["llama3"].get("bos") == "<|begin_of_text|>"
    # ChatML genuinely has no BOS; asserting its absence keeps the two cases distinct.
    assert "bos" not in RAW_TEMPLATES["chatml"]
