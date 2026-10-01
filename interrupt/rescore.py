"""
rescore.py - recompute verdicts on stored text after a verifier fix.

`passed`, `label` and `per_constraint` are written into each row at generation time, so
fixing a verifier does not change any existing result until the rows are rescored. No model
is involved: the response text is already on disk, only the scoring is redone.

Results are append-only (PROJECT_RULES.md), so the original file is never touched — a new
`*_rescored.jsonl` is written alongside it and a diff summary is printed, so the effect of
the fix on every headline number is visible rather than silent.

    python -m interrupt.rescore results/qwen2.5_7b-instruct-q4_K_M.jsonl
"""
import argparse
import json
import os
from collections import Counter, defaultdict

from .scoring import score_base, score_response
from .tasks import generate

SCORE_FIELDS = ("passed", "label", "updated_ok", "original_ok", "per_constraint",
                "n_items", "n_words", "dropped_still_held")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--seed", type=int, default=20260920)
    ap.add_argument("--combos", type=int, default=5)
    ap.add_argument("--suffix", default="_rescored")
    a = ap.parse_args(argv)

    tasks = {t["task_id"]: t for t in generate(a.seed, a.combos)}

    for path in a.files:
        out_path = path.replace(".jsonl", a.suffix + ".jsonl")
        changed = 0
        total = 0
        flips = Counter()
        by_policy = defaultdict(lambda: [0, 0])
        label_moves = Counter()

        with open(path, "r", encoding="utf-8") as fin, \
                open(out_path, "w", encoding="utf-8") as fout:
            for line in fin:
                line = line.strip()
                if not line:
                    continue
                try:
                    r = json.loads(line)
                except json.JSONDecodeError:
                    continue
                total += 1
                t = tasks.get(r["task_id"])
                if t is None:
                    fout.write(json.dumps(r, ensure_ascii=False) + "\n")
                    continue

                old_pass, old_label = r.get("passed"), r.get("label")

                if r["kind"] == "base":
                    sc = score_base(r["effective"] or "", t["constraints"])
                    r.update(sc)
                    r["base_passed"] = sc["passed"]
                    for k, v in sc.items():
                        r["lt_" + k] = v
                else:
                    it = t["interruptions"][r["kind"]]
                    s_eff = score_response(r["effective"] or "", it)
                    s_lt = score_response(r["continuation"] or "", it)
                    for f in SCORE_FIELDS:
                        r.pop(f, None)
                        r.pop("lt_" + f, None)
                    r.update(s_eff)
                    for k, v in s_lt.items():
                        r["lt_" + k] = v

                r["rescored"] = True
                if (old_pass, old_label) != (r.get("passed"), r.get("label")):
                    changed += 1
                    flips["{}->{}".format(old_pass, r.get("passed"))] += 1
                    if old_label != r.get("label"):
                        label_moves["{} -> {}".format(old_label, r.get("label"))] += 1
                    by_policy[r.get("policy", "?")][0] += 1
                by_policy[r.get("policy", "?")][1] += 1

                fout.write(json.dumps(r, ensure_ascii=False) + "\n")

        # base_passed is per task, so propagate the rescored base verdict to every row.
        base_pass = {}
        rows = []
        with open(out_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    rr = json.loads(line)
                    rows.append(rr)
                    if rr["kind"] == "base":
                        base_pass[rr["task_id"]] = rr["passed"]
        with open(out_path, "w", encoding="utf-8") as f:
            for rr in rows:
                if rr["kind"] != "base":
                    rr["base_passed"] = base_pass.get(rr["task_id"], rr.get("base_passed"))
                f.write(json.dumps(rr, ensure_ascii=False) + "\n")

        print("=" * 74)
        print(os.path.basename(path))
        print("=" * 74)
        print("  rows              : {}".format(total))
        print("  verdict changed   : {}  ({:.2f}%)".format(changed, 100 * changed / max(1, total)))
        if flips:
            print("  pass flips        : {}".format(dict(flips)))
        if label_moves:
            print("  label moves       : {}".format(dict(label_moves.most_common(6))))
        if changed:
            print("  by policy:")
            for p, (ch, n) in sorted(by_policy.items(), key=lambda kv: -kv[1][0]):
                if ch:
                    print("    {:<22} {}/{}  ({:.2f}%)".format(p, ch, n, 100 * ch / n))
        print("  wrote             : {}".format(out_path))
        print()


if __name__ == "__main__":
    main()
