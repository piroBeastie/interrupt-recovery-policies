"""
determinism.py - reviewer item 9.

The main run was stopped and resumed several times. The provenance note claims that makes
no difference to the results, because decoding is greedy with a fixed seed. This measures
that claim instead of asserting it: take rows written BEFORE the first restart, regenerate
them with identical inputs, and report the exact-match rate on the generated text.

An exact-match rate below 100% would mean rows produced in different segments of the run are
not comparable, and the restarts would have to be reported as a threat to validity.

    python -m interrupt.determinism results/qwen2.5_7b-instruct-q4_K_M.jsonl --n 20 --before 7351
"""
import argparse
import json
import random

from .policies import build, join_effective
from .run import chat, generate_raw
from .scoring import score_base, score_response


def load_rows(path):
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("results")
    ap.add_argument("--tasks", default="tasks.jsonl")
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--before", type=int, required=True,
                    help="only sample from the first N rows (those written pre-restart)")
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args(argv)

    tasks = {}
    with open(a.tasks, "r", encoding="utf-8") as f:
        for line in f:
            t = json.loads(line)
            tasks[t["task_id"]] = t

    rows = load_rows(a.results)[:a.before]
    if not rows:
        raise SystemExit("no rows in the pre-restart window")

    rng = random.Random(a.seed)
    sample = rng.sample(rows, min(a.n, len(rows)))

    model = sample[0]["model"]
    print("determinism check")
    print("  model            : {}".format(model))
    print("  sampled          : {} rows from the first {} (pre-restart)".format(
        len(sample), a.before))
    print("  decoding         : greedy, seed={}, num_predict={}, num_ctx={}".format(
        sample[0]["seed"], sample[0]["num_predict"], sample[0]["num_ctx"]))
    print()

    exact = 0
    label_same = 0
    pass_same = 0
    mismatches = []
    for i, r in enumerate(sample, 1):
        t = tasks[r["task_id"]]
        if r["kind"] == "base":
            messages = [{"role": "user", "content": t["prompt"]}]
            got, _, _, _ = chat(model, messages, r["seed"], r["num_predict"], r["num_ctx"])
            eff_new = got
        else:
            it = t["interruptions"][r["kind"]]
            pol = "continue" if r["policy"] == "continue-turn" else r["policy"]
            pr = build(pol, t, it, r.get("partial") or "", model=model)
            if pr.raw_prompt is not None:
                got, _, _, _ = generate_raw(model, pr.raw_prompt, r["seed"],
                                            r["num_predict"], r["num_ctx"], stop=pr.stop)
            else:
                got, _, _, _ = chat(model, pr.messages, r["seed"],
                                    r["num_predict"], r["num_ctx"])
            eff_new = got if pr.discarded else join_effective(pr.prefix, got)

        want = r["continuation"]
        ok = got == want
        exact += ok

        # Exact match is the strict test. What actually decides whether the restarts
        # threaten the conclusions is whether the SCORED OUTCOME moves.
        if r["kind"] == "base":
            sc = score_base(eff_new, t["constraints"])
            same_label = sc["label"] == r.get("label")
            same_pass = sc["passed"] == r.get("passed")
        else:
            sc = score_response(eff_new, t["interruptions"][r["kind"]])
            same_label = sc["label"] == r.get("label")
            same_pass = sc["passed"] == r.get("passed")
        label_same += same_label
        pass_same += same_pass

        print("  [{:>2}/{}] {:<8} {:<20} {:<11} {:<9} label:{:<7} pass:{}".format(
            i, len(sample), r["task_id"], r["policy"], r["kind"],
            "exact" if ok else "MISMATCH",
            "same" if same_label else "CHANGED",
            "same" if same_pass else "CHANGED"), flush=True)
        if not ok:
            mismatches.append((r, want, got, same_label, same_pass))

    print()
    print("  EXACT TEXT MATCH : {}/{}  ({:.1f}%)".format(
        exact, len(sample), 100 * exact / len(sample)))
    print("  SAME FAILURE LABEL: {}/{}  ({:.1f}%)".format(
        label_same, len(sample), 100 * label_same / len(sample)))
    print("  SAME PASS/FAIL    : {}/{}  ({:.1f}%)".format(
        pass_same, len(sample), 100 * pass_same / len(sample)))

    if mismatches:
        print()
        print("  text mismatches (first 3, truncated):")
        for r, want, got, sl, sp in mismatches[:3]:
            print("   ", r["task_id"], r["policy"], r["kind"],
                  "| label {} | pass {}".format("same" if sl else "CHANGED",
                                                "same" if sp else "CHANGED"))
            print("      stored  :", repr(want[:150]))
            print("      regen   :", repr(got[:150]))

    print()
    if exact == len(sample):
        print("  VERDICT: bit-exact reproducible.")
        return 0
    if pass_same == len(sample) and label_same == len(sample):
        print("  VERDICT: NOT bit-exact, but every scored outcome is unchanged.")
        print("  Generation is not bit-reproducible across restarts - greedy decoding on GPU")
        print("  breaks near-ties differently depending on batch and cache state. The wording")
        print("  drifts; the pass/fail verdict and failure label do not. Report as a stated")
        print("  limitation: results are reproducible at the level of the measured outcome,")
        print("  not at the level of the exact token string.")
        return 0
    print("  VERDICT: SCORED OUTCOMES MOVE between runs - this is a threat to validity and")
    print("  must be reported. Re-running the affected segment may be necessary.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
