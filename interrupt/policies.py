"""
policies.py - the six recovery policies.

Each policy answers one question: when the user interrupts mid-stream, what happens to the
tokens already generated and shown?

A policy returns a PolicyResult carrying:
  messages   - the chat turns sent to the model
  prefix     - text the user keeps on screen (survives the interruption)
  retracted  - words shown and then withdrawn (the user-visible cost)

The runner generates from `messages`, then the effective response - everything the user
ends up having received - is `prefix + continuation`.

Two conventions, both documented in DECISIONS.md because both favour the continue family
and a referee will ask:

  1. Cutting is by whitespace word, used as a stand-in for tokens (D4).
  2. When a kept prefix does not end at a line break, a newline is inserted before the
     continuation rather than concatenating mid-word (D6). This spares the continue
     policies a garbled join they would otherwise suffer.
"""
import re
from dataclasses import dataclass, field
from typing import List, Optional

from .tasks import build_prompt
from .verifiers import ITEM_RE

POLICIES = [
    "continue",
    "continue-instructed",
    "rewind-line",
    "rewind-half",
    "restart-merged",
    "restart-with-trace",
]

# Added after the first model completed, at reviewer request. Deliberately NOT in POLICIES:
# the default grid stays at six so an in-flight or resumed run cannot silently change shape.
# It is run explicitly, on the same tasks, for each model:
#     python -m interrupt.run --model <m> --policies continue-inline
EXTRA_POLICIES = ["continue-inline"]
ALL_POLICIES = POLICIES + EXTRA_POLICIES

# Reviewer rename: "continue" becomes "continue-turn" to distinguish it from the inline
# continuation policy. Results already written keep the old label - results are append-only
# and are never rewritten - so analysis normalises on read instead. Rows generated from the
# point the rename lands carry the new name directly.
POLICY_ALIAS = {"continue": "continue-turn"}

# Reporting order, including the policy added after the first model completes.
CANONICAL_ORDER = [
    "continue-turn",
    "continue-inline",
    "continue-instructed",
    "rewind-line",
    "rewind-half",
    "restart-merged",
    "restart-with-trace",
]

# restart-merged is the reference ceiling; every policy is reported as gap-to-ceiling.
CEILING_POLICY = "restart-merged"


def canon(policy):
    """Canonical reporting name for a policy label read from a results file."""
    return POLICY_ALIAS.get(policy, policy)

CONTINUE_INSTRUCTION = (
    "Continue from exactly where you stopped. Do not repeat anything you have already "
    "written. Make sure the finished answer as a whole obeys every requirement."
)

# --------------------------------------------------------------- continue-inline (H3)
#
# Every other policy goes through /api/chat, where the interruption necessarily becomes a
# new user TURN - and a turn boundary is exactly what appears to cue the model to restate
# the whole list. continue-inline removes the boundary: it builds the prompt by hand, leaves
# the assistant turn OPEN, and splices the interruption in as inline text, so generation
# resumes inside the model's own turn.
#
# That requires raw /api/generate and a template matched to the served weights. The two
# families differ, so the exact strings live here and are reproduced verbatim in
# DECISIONS.md. They were read from Ollama's own /api/show, not written from memory.
# The inline marker is a BARE PARENTHETICAL, settled by the gate (DECISIONS.md, item 11).
# The obvious first choice, "[user interrupts: ...]", names a speaker and so reads as a turn
# boundary - the very thing this policy exists to avoid. Measured on 12 real tasks at cut
# 0.5, it resumed only 8/12 (67%) while the bare parenthetical resumed 11/12 (92%).
# The parenthetical adds no instruction and no scaffold, so it does not smuggle in the
# continue-instructed effect; it is a pure formatting difference from continue-turn.
RAW_TEMPLATES = {
    "chatml": {  # qwen2.5
        "system": "<|im_start|>system\n{system}<|im_end|>\n",
        "prefix": "<|im_start|>user\n{request}<|im_end|>\n<|im_start|>assistant\n",
        "inline": "\n({injection})\n",
        "stop": ["<|im_end|>", "<|im_start|>"],
    },
    "llama3": {  # llama3.1
        # BOS. The chat API prepends <|begin_of_text|> (token 128000) for this family and
        # raw mode does not, so without it the raw prompt diverged from the cached chat
        # sequence at INDEX 0 -- continue-inline differed from continue-turn in splice
        # position AND a missing BOS token. Found 2026-09-30 in the llama cost table:
        # prompt_kv equalled prompt_nc exactly (127.3), i.e. zero cache sharing, where qwen
        # shared 106 of 123.4. ChatML has no BOS, which is why the earlier BOS gate passed:
        # it was run on qwen.
        "bos": "<|begin_of_text|>",
        "system": "<|start_header_id|>system<|end_header_id|>\n\n{system}<|eot_id|>",
        "prefix": ("<|start_header_id|>user<|end_header_id|>\n\n{request}<|eot_id|>"
                   "<|start_header_id|>assistant<|end_header_id|>\n\n"),
        "inline": "\n({injection})\n",
        "stop": ["<|eot_id|>", "<|start_header_id|>"],
    },
}

# The raw prompt must reproduce the system block the chat API injects from the model file,
# or continue-inline differs from continue-turn in TWO ways rather than one.
#
# The first implementation omitted it. On qwen that dropped a 21-token system prompt that
# every other policy received, and it also destroyed prefix reuse: the inline prompt shared
# 1 token with the cached state against continue-turn's 45, because the divergence began at
# token 0. Both the "differs only in splice position" claim and the KV-reuse cost figure were
# wrong as a result. Results produced before this fix are retained under an `_nosys` name and
# measure splice position CONFOUNDED with system-prompt absence.
INCLUDE_SYSTEM_IN_RAW = True


def model_family(model):
    m = (model or "").lower()
    if m.startswith("qwen"):
        return "chatml"
    if m.startswith("llama"):
        return "llama3"
    raise ValueError(
        "no raw template registered for {!r}; continue-inline needs one matched to the "
        "served weights - add it to RAW_TEMPLATES and log it in DECISIONS.md".format(model))


def build_inline_prompt(model, request, partial, injection, system=None):
    """
    The exact string sent to /api/generate with raw=true.

    `system` is the default system prompt the chat API would have injected for this model.
    It is included so that continue-inline differs from continue-turn in splice position
    alone. Pass system="" only to reproduce the earlier, confounded runs.
    """
    t = RAW_TEMPLATES[model_family(model)]
    if system is None:
        from .tokens import default_system
        try:
            system = default_system(model)
        except Exception:
            system = ""
    head = t.get("bos", "")
    if INCLUDE_SYSTEM_IN_RAW and system:
        head += t["system"].format(system=system)
    return (head
            + t["prefix"].format(request=request)
            + partial
            + t["inline"].format(injection=injection))


@dataclass
class PolicyResult:
    messages: List[dict]
    prefix: str
    retracted_words: int
    kept_words: int
    discarded: bool = False
    meta: dict = field(default_factory=dict)
    # When set, the runner calls /api/generate with raw=true using this exact string
    # instead of /api/chat with `messages`. Only continue-inline uses it.
    raw_prompt: Optional[str] = None
    stop: Optional[List[str]] = None


# ----------------------------------------------------------------- text surgery

_TOKEN_RE = re.compile(r"\S+")


def count_words(text):
    return len(_TOKEN_RE.findall(text or ""))


def cut_at_fraction(text, frac):
    """
    The first `frac` of `text` by whitespace word, preserving original whitespace and
    newlines exactly. frac=0.5 on a 10-word response returns the first 5 words.
    """
    if not text:
        return ""
    total = count_words(text)
    if total == 0:
        return ""
    k = max(1, int(round(total * frac)))
    pos = 0
    for i, m in enumerate(_TOKEN_RE.finditer(text), start=1):
        if i == k:
            pos = m.end()
            break
    return text[:pos]


def rewind_to_line(partial):
    """Drop the trailing (probably incomplete) line, keeping the line break."""
    i = partial.rfind("\n")
    return partial[:i + 1] if i >= 0 else ""


def rewind_half(partial, mode="items"):
    """
    Keep the first half of the COMPLETE list items shown (D2, answered 2026-09-20).

    A "complete" item is one whose line has been finished; the trailing line is treated as
    still being written unless the partial ends at a line break. Keeping floor(n/2) of them
    always lands on a clean boundary and is strictly deeper than rewind-line, so the policy
    isolates rewind depth instead of confounding it with fragment damage.

        "- A\\n- B\\n- C"   ->  "- A\\n"        (rewind-line would give "- A\\n- B\\n")

    mode="words" is the superseded definition, kept only so the smoke run that exposed the
    problem stays reproducible. It cuts by word count and therefore leaves a mid-item
    fragment essentially always - see DECISIONS.md D11.

    With no complete item to rewind to, nothing is kept. After D11 every task asks for a
    list, so this is the rare case of a model ignoring the requested format, and those
    responses fail base scoring anyway.
    """
    if mode == "words":
        return cut_at_fraction(partial, 0.5)

    lines = partial.split("\n")
    ends_clean = partial.endswith("\n")
    complete = [
        i for i, ln in enumerate(lines)
        if ITEM_RE.match(ln) and not (i == len(lines) - 1 and not ends_clean)
    ]
    keep_n = len(complete) // 2
    if keep_n == 0:
        return ""
    return "\n".join(lines[:complete[keep_n - 1] + 1]) + "\n"


def join_effective(prefix, continuation):
    """
    Stitch what stayed on screen to what the model produced next. A newline is inserted
    when the prefix does not already end at a line break (D6).
    """
    if not prefix:
        return continuation
    if prefix.endswith("\n") or continuation.startswith("\n"):
        return prefix + continuation
    return prefix + "\n" + continuation


# ----------------------------------------------------------------- the policies

def build(policy, task, interruption, partial, model=None):
    """
    Build the request for `policy`. `partial` is the text already streamed to the user at
    the moment of interruption. `model` is only needed by continue-inline, which has to
    match the served weights' raw template.
    """
    req = task["prompt"]
    msg = interruption["message"]
    shown = count_words(partial)

    if policy == "continue-inline":
        if model is None:
            raise ValueError("continue-inline needs the model name to pick a raw template")
        fam = RAW_TEMPLATES[model_family(model)]
        return PolicyResult(
            messages=[],
            prefix=partial,
            retracted_words=0,
            kept_words=shown,
            raw_prompt=build_inline_prompt(model, req, partial, msg),
            stop=fam["stop"],
            meta={"template_family": model_family(model)},
        )

    if policy == "continue":
        return PolicyResult(
            messages=[
                {"role": "user", "content": req},
                {"role": "assistant", "content": partial},
                {"role": "user", "content": msg},
            ],
            prefix=partial,
            retracted_words=0,
            kept_words=shown,
        )

    if policy == "continue-instructed":
        return PolicyResult(
            messages=[
                {"role": "user", "content": req},
                {"role": "assistant", "content": partial},
                {"role": "user", "content": msg + " " + CONTINUE_INSTRUCTION},
            ],
            prefix=partial,
            retracted_words=0,
            kept_words=shown,
        )

    if policy in ("rewind-line", "rewind-half"):
        # The rewind UNIT is a property of the task, not of the policy. Main-grid tasks are
        # answered as lists and rewind by line; prose-stratum tasks carry
        # _rewind_unit="sentence" and rewind by sentence instead (see interrupt/prose.py).
        # Without this, both rewind policies are undefined on prose -- rewind-line kept
        # nothing at all on 40% of prose responses, which is what forced D11.
        unit = task.get("_rewind_unit", "line")
        if unit == "sentence":
            from .prose import rewind_half_sentences, rewind_to_sentence
            kept = (rewind_to_sentence(partial) if policy == "rewind-line"
                    else rewind_half_sentences(partial))
        elif policy == "rewind-line":
            kept = rewind_to_line(partial)
        else:
            kept = rewind_half(partial, task.get("_rewind_half_mode", "items"))
        return PolicyResult(
            messages=[
                {"role": "user", "content": req},
                {"role": "assistant", "content": kept},
                {"role": "user", "content": msg},
            ],
            prefix=kept,
            retracted_words=shown - count_words(kept),
            kept_words=count_words(kept),
        )

    # Both restart policies discard the partial and re-ask with every constraint now in
    # force - that is what "merged" means: the original topic plus the updated rule set.
    merged = build_prompt(task["topic"], interruption["active"])

    if policy == "restart-merged":
        return PolicyResult(
            messages=[{"role": "user", "content": merged}],
            prefix="",
            retracted_words=shown,
            kept_words=0,
            discarded=True,
        )

    if policy == "restart-with-trace":
        traced = (
            merged
            + "\n\nYou had already started writing this draft:\n---\n"
            + partial
            + "\n---\nDiscard that draft and write the complete answer again from the "
              "beginning, obeying every requirement above."
        )
        return PolicyResult(
            messages=[{"role": "user", "content": traced}],
            prefix="",
            retracted_words=shown,
            kept_words=0,
            discarded=True,
            meta={"trace_words": shown},
        )

    raise ValueError("unknown policy: " + repr(policy))
