"""
run.py - resumable experiment runner.

One JSONL row per generation, appended and flushed immediately. Re-running the same
command skips rows already present (PROJECT_RULES.md: "Long runs must be resumable"), so an
overnight job that dies at 70% resumes from 70%.

Per task and model the uninterrupted base response is generated once, scored against the
task's original constraints, and reused for every cut point, interruption type and policy.

  generations per task = 1 base + (len(kinds) x len(cuts) x len(policies))
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import timedelta

from .policies import (ALL_POLICIES, POLICIES, build, count_words, cut_at_fraction,
                       join_effective)
from .scoring import expected_items, score_base, score_response
from .tasks import generate
from .verifiers import describe

HOST = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434")
KINDS = ["additive", "revision", "retraction"]
DEFAULT_CUTS = [0.25, 0.50, 0.75]


# ----------------------------------------------------------------- ollama client

def _post(path, body, timeout=600, retries=5):
    """
    POST with bounded retries.

    An unattended 16,500-generation run makes that many localhost calls, and a single
    transient failure - a model reload, a momentary timeout, the server restarting - would
    otherwise kill the whole night. Retries back off and then give up; the resume logic
    handles anything that still fails.
    """
    data = json.dumps(body).encode("utf-8")
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(
                HOST + path, data=data, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read())
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError,
                json.JSONDecodeError) as e:
            last = e
            if attempt == retries - 1:
                break
            wait = min(30, 2 ** attempt)
            print("    [retry {}/{}] {}: {} - waiting {}s".format(
                attempt + 1, retries - 1, type(e).__name__, e, wait), flush=True)
            time.sleep(wait)
    raise RuntimeError("ollama request failed after {} attempts: {}".format(retries, last))


def _get(path, timeout=30):
    with urllib.request.urlopen(HOST + path, timeout=timeout) as r:
        return json.loads(r.read())


def ollama_version():
    try:
        return _get("/api/version").get("version", "unknown")
    except Exception:
        return "unreachable"


def model_info(model):
    """Digest and quantization, logged in every row so results are traceable to weights."""
    try:
        d = _post("/api/show", {"model": model})
        details = d.get("details", {}) or {}
        return {
            "quantization": details.get("quantization_level", "unknown"),
            "parameter_size": details.get("parameter_size", "unknown"),
            "family": details.get("family", "unknown"),
        }
    except Exception as e:
        return {"quantization": "unknown", "parameter_size": "unknown",
                "family": "unknown", "show_error": str(e)}


def processor_for(model):
    """
    Whether Ollama placed this model on GPU or CPU, stamped into every row.

    Added after a silent CPU fallback went undetected: the GPU entered a bad device state
    mid-project, Ollama loaded the model on CPU instead, and the run proceeded at a fifth
    of the expected speed with nothing in the data to show it. Throughput is a symptom, not
    a record. `verify_complete` asserts this field is single-valued, so a file containing a
    mix of GPU- and CPU-produced rows now fails the gate instead of passing silently.
    """
    try:
        d = _get("/api/ps")
        for m in d.get("models", []):
            if m.get("name") == model or m.get("model") == model:
                size = m.get("size") or 0
                vram = m.get("size_vram") or 0
                if size <= 0:
                    return "unknown"
                frac = vram / size
                if frac >= 0.99:
                    return "100% GPU"
                if frac <= 0.01:
                    return "100% CPU"
                return "{:.0f}% GPU".format(100 * frac)
    except Exception:
        pass
    return "unknown"


def chat(model, messages, seed, num_predict, num_ctx, keep_alive="30m"):
    """One greedy generation. Returns (text, new_tokens, prompt_tokens, wall_seconds)."""
    t0 = time.time()
    out = _post("/api/chat", {
        "model": model,
        "messages": messages,
        "stream": False,
        "keep_alive": keep_alive,
        "options": {
            "temperature": 0,
            "seed": seed,
            "num_predict": num_predict,
            "num_ctx": num_ctx,
        },
    })
    return (
        out["message"]["content"],
        out.get("eval_count", 0),
        out.get("prompt_eval_count", 0),
        time.time() - t0,
    )


def generate_raw(model, prompt, seed, num_predict, num_ctx, stop=None, keep_alive="30m"):
    """
    One greedy generation from a hand-built prompt, bypassing the chat template.

    Used only by continue-inline, which needs the assistant turn left open. `raw: true`
    tells Ollama to send the string through untouched.
    """
    t0 = time.time()
    body = {
        "model": model,
        "prompt": prompt,
        "raw": True,
        "stream": False,
        "keep_alive": keep_alive,
        "options": {
            "temperature": 0,
            "seed": seed,
            "num_predict": num_predict,
            "num_ctx": num_ctx,
        },
    }
    if stop:
        body["options"]["stop"] = stop
    out = _post("/api/generate", body)
    return (
        out.get("response", ""),
        out.get("eval_count", 0),
        out.get("prompt_eval_count", 0),
        time.time() - t0,
    )


# ----------------------------------------------------------------- resume

def row_key(model, task_id, kind, policy, cut):
    return "{}|{}|{}|{}|{}".format(model, task_id, kind, policy, cut)


def load_done(path):
    """Return (done_keys, base_text_by_task). Tolerates a truncated final line."""
    done, base_text = set(), {}
    if not os.path.exists(path):
        return done, base_text
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue  # a partial row from a hard kill; it will be regenerated
            if "key" in r:
                done.add(r["key"])
            if r.get("kind") == "base" and r.get("effective") is not None:
                base_text[r["task_id"]] = r["effective"]
    return done, base_text


def load_tasks(args):
    """
    The task source for a run. One function so that `run` and `estimate` can never disagree
    about what is about to be generated -- they read the same tasks from the same switch.
    """
    if getattr(args, "stratum", "list") == "prose":
        from .prose import generate_prose
        return generate_prose(args.prose_seed, args.prose_n)
    return generate(args.seed, args.combos)


# ----------------------------------------------------------------- main loop

def run(args):
    tasks = list(load_tasks(args))
    if args.limit:
        tasks = tasks[:args.limit]

    cuts = [float(c) for c in args.cuts.split(",")]
    policies = [p.strip() for p in args.policies.split(",")]
    for p in policies:
        if p not in ALL_POLICIES:
            raise SystemExit("unknown policy: {} (known: {})".format(
                p, ", ".join(ALL_POLICIES)))
    kinds = [k.strip() for k in args.kinds.split(",")]

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    done, base_text = load_done(args.out)

    info = model_info(args.model)
    ver = ollama_version()
    # Warm the model so /api/ps can report its placement, then stamp that placement into
    # every row. A CPU fallback is otherwise invisible in the data.
    try:
        chat(args.model, [{"role": "user", "content": "hi"}], args.seed, 1, args.num_ctx)
    except Exception:
        pass
    proc = processor_for(args.model)
    stamp = {
        "model": args.model,
        "ollama_version": ver,
        "processor": proc,
        "seed": args.seed,
        "num_ctx": args.num_ctx,
        "num_predict": args.num_predict,
        "temperature": 0,
        "task_seed": args.seed,
        **info,
    }

    per_task = 1 + len(kinds) * len(cuts) * len(policies)
    total = len(tasks) * per_task
    remaining = total - sum(
        1 for t in tasks for k in _all_keys(args.model, t, kinds, cuts, policies)
        if k in done
    )

    print("model         : {}  ({}, {})".format(args.model, info["parameter_size"],
                                                info["quantization"]))
    print("ollama        : {}".format(ver))
    print("processor     : {}".format(proc))
    if "CPU" in proc:
        print("  WARNING: model is on CPU. Expect ~5x slower generation and a provenance")
        print("  mismatch with GPU-produced runs. Fix the GPU before relying on this.")
    print("tasks         : {}".format(len(tasks)))
    print("grid          : {} kinds x {} cuts x {} policies  (+1 base) = {}/task".format(
        len(kinds), len(cuts), len(policies), per_task))
    print("generations   : {} total, {} already done, {} to do".format(
        total, total - remaining, remaining))
    print("output        : {}".format(args.out))
    print()

    if remaining == 0:
        print("nothing to do - all rows already present.")
        return

    f = open(args.out, "a", encoding="utf-8")
    n_done = 0
    t_start = time.time()
    lat = []

    try:
        for t in tasks:
            tid = t["task_id"]

            # ---- base response (once per task per model)
            bkey = row_key(args.model, tid, "base", "base", 0.0)
            if bkey in done:
                full = base_text.get(tid)
                if full is None:
                    # Row exists but text is missing; regenerate rather than guess.
                    done.discard(bkey)
            if bkey not in done:
                full, ntok, ptok, wall = chat(args.model, [{"role": "user", "content": t["prompt"]}],
                                              args.seed, args.num_predict, args.num_ctx)
                sc = score_base(full, t["constraints"])
                f.write(json.dumps({
                    "key": bkey, "task_id": tid, "domain": t["domain"], "topic": t["topic"],
                    "kind": "base", "policy": "base", "cut": 0.0,
                    "constraints": [describe(c) for c in t["constraints"]],
                    "expected_items": expected_items(t["constraints"]),
                    "prefix_words": 0, "retracted_words": 0,
                    "regen_tokens": ntok, "prompt_tokens": ptok, "wall_s": round(wall, 3),
                    "effective": full, "continuation": full, "partial": None,
                    "base_passed": sc["passed"],
                    **{("lt_" + k): v for k, v in sc.items()},
                    **sc, **stamp,
                }, ensure_ascii=False) + "\n")
                f.flush()
                base_text[tid] = full
                done.add(bkey)
                lat.append(wall)
                n_done += 1
                _progress(n_done, remaining, t_start, lat)

            base_passed = None  # recomputed below from the stored base text
            bsc = score_base(base_text[tid], t["constraints"])
            base_passed = bsc["passed"]

            # ---- interrupted runs
            for cut in cuts:
                partial = cut_at_fraction(base_text[tid], cut)
                for kind in kinds:
                    interruption = t["interruptions"].get(kind)
                    if interruption is None:
                        continue
                    for policy in policies:
                        key = row_key(args.model, tid, kind, policy, cut)
                        if key in done:
                            continue
                        pr = build(policy, t, interruption, partial, model=args.model)
                        if pr.raw_prompt is not None:
                            cont, ntok, ptok, wall = generate_raw(
                                args.model, pr.raw_prompt, args.seed,
                                args.num_predict, args.num_ctx, stop=pr.stop)
                        else:
                            cont, ntok, ptok, wall = chat(
                                args.model, pr.messages, args.seed,
                                args.num_predict, args.num_ctx)
                        eff = cont if pr.discarded else join_effective(pr.prefix, cont)

                        s_eff = score_response(eff, interruption)
                        s_lt = score_response(cont, interruption)

                        f.write(json.dumps({
                            "key": key, "task_id": tid, "domain": t["domain"], "topic": t["topic"],
                            "kind": kind, "policy": policy, "cut": cut,
                            "constraints": [describe(c) for c in interruption["active"]],
                            "updated": describe(interruption["updated"]) if interruption["updated"] else None,
                            "dropped": describe(interruption["dropped"]) if interruption["dropped"] else None,
                            "expected_items": expected_items(interruption["active"]),
                            "shown_words": count_words(partial),
                            "prefix_words": pr.kept_words,
                            "retracted_words": pr.retracted_words,
                            "regen_tokens": ntok, "prompt_tokens": ptok, "wall_s": round(wall, 3),
                            "effective": eff, "continuation": cont, "partial": partial,
                            "base_passed": base_passed,
                            **s_eff,
                            **{("lt_" + k): v for k, v in s_lt.items()},
                            **stamp,
                        }, ensure_ascii=False) + "\n")
                        f.flush()
                        done.add(key)
                        lat.append(wall)
                        n_done += 1
                        _progress(n_done, remaining, t_start, lat)
    except KeyboardInterrupt:
        print("\ninterrupted - {} rows written, resume with the same command.".format(n_done))
    finally:
        f.close()

    dt = time.time() - t_start
    print("\ndone: {} generations in {}  ({:.2f}s/gen)".format(
        n_done, timedelta(seconds=int(dt)), dt / max(1, n_done)))


def _all_keys(model, t, kinds, cuts, policies):
    yield row_key(model, t["task_id"], "base", "base", 0.0)
    for cut in cuts:
        for kind in kinds:
            if kind not in t["interruptions"]:
                continue
            for p in policies:
                yield row_key(model, t["task_id"], kind, p, cut)


def _progress(n, total, t0, lat):
    if n % 10 and n != total:
        return
    el = time.time() - t0
    rate = el / max(1, n)
    eta = rate * (total - n)
    print("  {:>6}/{:<6}  {:.2f}s/gen  elapsed {}  eta {}".format(
        n, total, rate, timedelta(seconds=int(el)), timedelta(seconds=int(eta))), flush=True)


# ----------------------------------------------------------------- estimate mode

def estimate(args):
    """
    Time a handful of real generations, then project the full grid. PROJECT_RULES.md requires
    this before any run longer than 30 minutes.
    """
    tasks = list(load_tasks(args))
    n_tasks = args.limit or len(tasks)
    cuts = [float(c) for c in args.cuts.split(",")]
    policies = [p.strip() for p in args.policies.split(",")]
    kinds = [k.strip() for k in args.kinds.split(",")]
    per_task = 1 + len(kinds) * len(cuts) * len(policies)
    total = n_tasks * per_task

    print("calibrating on {} generations...".format(args.calibrate))
    samples = []
    t = tasks[0]
    full, _, _, wall = chat(args.model, [{"role": "user", "content": t["prompt"]}],
                            args.seed, args.num_predict, args.num_ctx)
    samples.append(wall)
    partial = cut_at_fraction(full, 0.5)
    interruption = t["interruptions"]["revision"]
    i = 0
    while len(samples) < args.calibrate:
        policy = POLICIES[i % len(POLICIES)]
        pr = build(policy, t, interruption, partial)
        _, _, _, wall = chat(args.model, pr.messages, args.seed, args.num_predict, args.num_ctx)
        samples.append(wall)
        i += 1

    mean = sum(samples) / len(samples)
    lo, hi = min(samples), max(samples)
    print()
    print("  per-generation: mean {:.2f}s   min {:.2f}s   max {:.2f}s   (n={})".format(
        mean, lo, hi, len(samples)))
    print("  grid          : {} tasks x {}/task = {} generations".format(
        n_tasks, per_task, total))
    print()
    print("  ESTIMATE      : {}   (range {} - {})".format(
        timedelta(seconds=int(mean * total)),
        timedelta(seconds=int(lo * total)),
        timedelta(seconds=int(hi * total))))
    hours = mean * total / 3600
    if hours > 10:
        red_tasks, red_cuts = 200, 2
        red_total = red_tasks * (1 + len(kinds) * red_cuts * len(policies))
        print()
        print("  Over the ~10h budget in PLAN.md. Reduced grid ({} tasks, {} cuts): {}".format(
            red_tasks, red_cuts, timedelta(seconds=int(mean * red_total))))
    return mean, total


def main(argv=None):
    ap = argparse.ArgumentParser(description="interrupt-policy experiment runner")
    ap.add_argument("--model", default="qwen2.5:1.5b-instruct-q4_K_M")
    ap.add_argument("--policies", default=",".join(POLICIES))
    ap.add_argument("--kinds", default=",".join(KINDS))
    ap.add_argument("--cuts", default=",".join(str(c) for c in DEFAULT_CUTS))
    ap.add_argument("--limit", type=int, default=0, help="cap number of tasks (0 = all)")
    ap.add_argument("--seed", type=int, default=20260920)
    ap.add_argument("--combos", type=int, default=5)
    ap.add_argument("--stratum", choices=["list", "prose"], default="list",
                    help="'list' is the main grid (bulleted answers, line-unit rewinds); "
                         "'prose' is the prose stratum (sentence-unit rewinds), which exists "
                         "to test whether the findings are an artefact of list formatting")
    ap.add_argument("--prose-seed", type=int, default=20260927)
    ap.add_argument("--prose-n", type=int, default=50)
    ap.add_argument("--num-predict", type=int, default=300)
    ap.add_argument("--num-ctx", type=int, default=4096)
    ap.add_argument("--out", default=None)
    ap.add_argument("--estimate", action="store_true", help="time a sample and project, do not run")
    ap.add_argument("--calibrate", type=int, default=8)
    args = ap.parse_args(argv)

    if args.out is None:
        safe = args.model.replace(":", "_").replace("/", "_")
        args.out = os.path.join("results", safe + ".jsonl")

    if args.estimate:
        estimate(args)
    else:
        run(args)


if __name__ == "__main__":
    main()
