"""
Pilot: recovery policies for mid-generation interruption, scored with verifiable constraints.
Policies:
  continue : keep partial response as an assistant turn, add interrupting user turn, continue
  rewind   : drop the trailing incomplete line of the partial, then same as continue
  restart  : discard partial, re-ask with original request + update merged
Metrics: pass / inertia (update ignored) / displacement (original constraint broken) / both,
         plus tokens retracted (shown then withdrawn) and tokens regenerated.
"""
import json, re, time, sys
from llama_cpp import Llama

MODEL = "/home/claude/models/qwen2.5-1.5b-instruct-q4_k_m.gguf"
CUT_FRAC = 0.4
WORDS_PER_ITEM = 20

SCENARIOS = [
    dict(task="a packing list for a beach trip", n=3, kw="sunscreen", extra="water"),
    dict(task="study tips for final exams", n=4, kw="sleep", extra="notes"),
    dict(task="healthy breakfast ideas", n=3, kw="oats", extra="eggs"),
    dict(task="reasons to learn Python", n=4, kw="libraries", extra="jobs"),
    dict(task="a weekend chores list", n=3, kw="laundry", extra="dishes"),
    dict(task="tips for a first job interview", n=4, kw="research", extra="questions"),
]

def base_prompt(s, n):
    return (f"Give me {s['task']}. Exactly {n} items as a bulleted list, one line per item. "
            f"One item must mention '{s['kw']}'. Keep the whole answer under {WORDS_PER_ITEM*n} words.")

def injection(s, kind):
    if kind == "revision":
        return f"Wait, actually make it {s['n']+2} items instead of {s['n']}."
    return f"Wait, also one of the items must mention '{s['extra']}'."

ITEM_RE = re.compile(r"^\s*(?:[-*\u2022]|\d+[.)])\s+\S", re.M)
def count_items(t): return len(ITEM_RE.findall(t))
def nwords(t): return len(t.split())
def has(t, w): return w.lower() in t.lower()

def score(text, s, kind):
    n_new = s["n"] + 2 if kind == "revision" else s["n"]
    if kind == "none":
        ok = count_items(text) == s["n"] and has(text, s["kw"]) and nwords(text) <= WORDS_PER_ITEM*s["n"] + 10
        return dict(label="pass" if ok else "base_fail", items=count_items(text), words=nwords(text), kw=has(text, s["kw"]), extra=has(text, s["extra"]))
    orig_ok = has(text, s["kw"]) and nwords(text) <= WORDS_PER_ITEM * n_new + 10
    if kind == "revision":
        upd_ok = count_items(text) == n_new
    else:
        upd_ok = has(text, s["extra"]) and count_items(text) == s["n"]
    if upd_ok and orig_ok: lab = "pass"
    elif not upd_ok and orig_ok: lab = "inertia"
    elif upd_ok and not orig_ok: lab = "displacement"
    else: lab = "both"
    return dict(label=lab, items=count_items(text), words=nwords(text),
                kw=has(text, s["kw"]), extra=has(text, s["extra"]))

def gen(llm, messages, max_tokens=110):
    out = llm.create_chat_completion(messages=messages, max_tokens=max_tokens, temperature=0)
    return out["choices"][0]["message"]["content"], out["usage"]["completion_tokens"]

def cut(text, frac):
    w = text.split(); k = max(1, int(len(w) * frac))
    # rebuild preserving newlines: cut by character position of the k-th word
    pos, cnt = 0, 0
    for m in re.finditer(r"\S+", text):
        cnt += 1
        if cnt == k: pos = m.end(); break
    return text[:pos]

def rewind_to_line(partial):
    i = partial.rfind("\n")
    return partial[:i+1] if i > 0 else ""

def main():
    a, b = int(sys.argv[1]), int(sys.argv[2])
    llm = Llama(model_path=MODEL, n_ctx=2048, n_threads=1, verbose=False)
    rows = []
    t0 = time.time()
    for s in SCENARIOS[a:b]:
        req = base_prompt(s, s["n"])
        full, ntok = gen(llm, [{"role": "user", "content": req}])
        partial = cut(full, CUT_FRAC)
        base_sc = score(full, s, "none")
        rows.append(dict(task=s["task"], kind="base", policy="base", retracted_words=0, regen_tokens=ntok, **base_sc, last_turn_label=base_sc["label"], effective=full))
        print(f"\n### {s['task']} | base items={count_items(full)} words={nwords(full)}", flush=True)
        for kind in ["revision", "additive"]:
            inj = injection(s, kind)
            for pol in ["continue", "rewind", "restart"]:
                if pol == "continue":
                    kept = partial
                    cont, ct = gen(llm, [{"role": "user", "content": req},
                                         {"role": "assistant", "content": kept},
                                         {"role": "user", "content": inj}])
                    eff = kept + ("\n" if not kept.endswith("\n") else "") + cont
                    retracted = 0
                elif pol == "rewind":
                    kept = rewind_to_line(partial)
                    cont, ct = gen(llm, [{"role": "user", "content": req},
                                         {"role": "assistant", "content": kept},
                                         {"role": "user", "content": inj}])
                    eff = kept + cont
                    retracted = nwords(partial) - nwords(kept)
                else:
                    merged = req + " Update: " + inj
                    cont, ct = gen(llm, [{"role": "user", "content": merged}])
                    eff = cont
                    retracted = nwords(partial)
                sc = score(eff, s, kind)
                sc_last = score(cont, s, kind)  # what the new turn alone would score
                row = dict(task=s["task"], kind=kind, policy=pol, retracted_words=retracted,
                           regen_tokens=ct, **sc, last_turn_label=sc_last["label"], effective=eff)
                rows.append(row)
                print(f"  {kind:9s} {pol:9s} -> {sc['label']:13s} items={sc['items']} words={sc['words']} "
                      f"kw={sc['kw']} extra={sc['extra']} retracted={retracted} regen={ct} "
                      f"[{time.time()-t0:.0f}s]", flush=True)
    with open("/home/claude/pilot_results.jsonl", "a") as f:
        for r in rows: f.write(json.dumps(r) + "\n")
    # summary
    from collections import Counter, defaultdict
    agg = defaultdict(Counter); cost = defaultdict(lambda: [0, 0, 0])
    for r in rows:
        agg[(r["kind"], r["policy"])][r["label"]] += 1
        c = cost[(r["kind"], r["policy"])]; c[0] += r["retracted_words"]; c[1] += r["regen_tokens"]; c[2] += 1
    print("\n=== SUMMARY (n per cell = %d) ===" % len(SCENARIOS))
    print(f"{'kind':9s} {'policy':9s} {'pass':>5s} {'inert':>5s} {'displ':>5s} {'both':>5s} {'retract_w':>10s} {'regen_tok':>10s}")
    for (kind, pol), c in agg.items():
        k = cost[(kind, pol)]
        print(f"{kind:9s} {pol:9s} {c['pass']:5d} {c['inertia']:5d} {c['displacement']:5d} {c['both']:5d} "
              f"{k[0]/k[2]:10.1f} {k[1]/k[2]:10.1f}")

if __name__ == "__main__":
    main()
