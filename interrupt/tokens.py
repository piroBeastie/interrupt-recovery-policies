"""
tokens.py - deterministic tokenisation against the served GGUF vocabulary.

Ollama's `prompt_eval_count` reports only the tokens it actually had to evaluate, so it
already nets out whatever the server's prefix cache happened to hold. That makes it useless
as a cost measure: the same prompt can report wildly different counts depending on what ran
before it. Compute cost is therefore measured here, by tokenising with the exact vocabulary
of the served weights (`llama_cpp`, `vocab_only=True` - no weights loaded, no GPU touched).

Two accountings are reported (DECISIONS.md, reviewer item 7):

  no-cache   every token in the prompt must be evaluated. The honest cost for a server with
             no prefix cache, or a request that lands on a cold worker.

  KV-reuse   only tokens that were NOT already in the cache at the moment of interruption.
             Before the interruption the model had already evaluated the templated request
             plus the partial response it was mid-way through emitting; a policy whose new
             prompt shares that prefix pays only for the divergent tail.

The second is the one that decides whether restart-merged's apparent token cheapness in the
no-cache view survives. A continue policy re-sends the whole partial, but under KV-reuse it
re-sends nothing it has not already paid for - whereas restart-merged's merged request
diverges from the cached prefix almost immediately and pays nearly in full.
"""
import functools
import json
import os

MODELS_DIR = os.environ.get("OLLAMA_MODELS", r"D:\ollama-models")
_MANIFEST_ROOT = os.path.join(MODELS_DIR, "manifests", "registry.ollama.ai", "library")
_MODEL_MEDIA = "application/vnd.ollama.image.model"


def gguf_path(model):
    """Resolve an Ollama model tag to the GGUF blob holding its weights and vocabulary."""
    if ":" in model:
        name, tag = model.split(":", 1)
    else:
        name, tag = model, "latest"
    manifest = os.path.join(_MANIFEST_ROOT, name, tag)
    if not os.path.exists(manifest):
        raise FileNotFoundError("no Ollama manifest for {!r} at {}".format(model, manifest))
    with open(manifest, "r", encoding="utf-8") as f:
        m = json.load(f)
    for layer in m.get("layers", []):
        if layer.get("mediaType") == _MODEL_MEDIA:
            digest = layer["digest"].replace(":", "-")
            blob = os.path.join(MODELS_DIR, "blobs", digest)
            if not os.path.exists(blob):
                raise FileNotFoundError("manifest points at a missing blob: " + blob)
            return blob
    raise ValueError("no model layer in manifest for " + model)


@functools.lru_cache(maxsize=4)
def _vocab(model):
    """A vocabulary-only handle. Loads no weights, allocates no GPU memory."""
    from llama_cpp import Llama
    return Llama(model_path=gguf_path(model), vocab_only=True, verbose=False)


def tokenize(model, text, add_bos=False):
    """Token ids for `text` under the served vocabulary."""
    return _vocab(model).tokenize(text.encode("utf-8"), add_bos=add_bos, special=True)


def n_tokens(model, text, add_bos=False):
    return len(tokenize(model, text, add_bos=add_bos))


# --------------------------------------------------------------- chat rendering
#
# To count prompt tokens the templated string must be reconstructed exactly as the server
# builds it. These follow the templates read from Ollama's /api/show; `validate_rendering()`
# checks them against real logged prompt_eval_count values rather than trusting them.

@functools.lru_cache(maxsize=8)
def default_system(model):
    """
    The system prompt Ollama injects from the Modelfile when the caller supplies none.

    qwen2.5 ships one ("You are Qwen, created by Alibaba Cloud..."); llama3.1 does not.
    Omitting it understated every qwen prompt by exactly 21 tokens, which is how it was
    caught - see validate_rendering().
    """
    import urllib.request
    host = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434")
    req = urllib.request.Request(
        host + "/api/show",
        data=json.dumps({"model": model}).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read()).get("system") or ""


def render_chat(family, messages, add_generation_prompt=True, system=""):
    if family == "chatml":
        out = []
        if system:
            out.append("<|im_start|>system\n{}<|im_end|>\n".format(system))
        for m in messages:
            out.append("<|im_start|>{}\n{}<|im_end|>\n".format(m["role"], m["content"]))
        if add_generation_prompt:
            out.append("<|im_start|>assistant\n")
        return "".join(out)
    if family == "llama3":
        out = ["<|begin_of_text|>"]
        if system:
            out.append("<|start_header_id|>system<|end_header_id|>\n\n{}<|eot_id|>".format(
                system))
        for m in messages:
            out.append("<|start_header_id|>{}<|end_header_id|>\n\n{}<|eot_id|>".format(
                m["role"], m["content"]))
        if add_generation_prompt:
            out.append("<|start_header_id|>assistant<|end_header_id|>\n\n")
        return "".join(out)
    raise ValueError("unknown template family: " + repr(family))


def common_prefix_len(a, b):
    """Length of the shared leading token run - how much of `b` the cache already holds."""
    n = min(len(a), len(b))
    i = 0
    while i < n and a[i] == b[i]:
        i += 1
    return i


def cached_sequence(model, family, request, partial):
    """
    What the server had evaluated at the instant of interruption: the templated request
    plus the partial response the model had emitted so far, with the assistant turn still
    open (no closing token - it had not finished).
    """
    head = render_chat(family, [{"role": "user", "content": request}],
                       add_generation_prompt=True, system=default_system(model))
    return tokenize(model, head + partial)


def cost(model, family, prompt_text, request, partial):
    """
    Returns (no_cache, kv_reuse) prompt-token costs for one generation.

    no_cache : every token of the prompt.
    kv_reuse : tokens beyond the longest prefix shared with what was already cached.
    """
    new = tokenize(model, prompt_text)
    cached = cached_sequence(model, family, request, partial)
    shared = common_prefix_len(cached, new)
    return len(new), len(new) - shared


def validate_rendering(model, family, samples):
    """
    Check the reconstructed template against real logged prompt_eval_count values.

    `samples` is an iterable of (messages, logged_prompt_tokens). Ollama's count nets out
    whatever its prefix cache held, so it can read LOWER than the true prompt length; a
    reconstruction that is correct should never read HIGHER by a constant. A constant
    non-zero offset means the template is wrong - that is exactly how the missing qwen
    system prompt was found.

    Returns (n, exact_matches, list_of_diffs).
    """
    sys_prompt = default_system(model)
    diffs = []
    for messages, logged in samples:
        mine = n_tokens(model, render_chat(family, messages, system=sys_prompt))
        diffs.append(mine - logged)
    exact = sum(1 for d in diffs if d == 0)
    return len(diffs), exact, diffs
