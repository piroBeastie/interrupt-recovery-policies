"""
sample_for_labelling.py - PLAN.md Phase 4.

Draws 50 effective responses stratified by (policy x rule-based label) and writes a BLIND
labelling sheet plus a hidden key. The point is to find out whether the rule-based verifiers
agree with a human, so the sheet must show everything needed to judge and nothing that gives
the answer away:

  shown   the original request, what the user said mid-stream, the constraints now in force,
          and the full effective response
  hidden  the rule-based pass/fail, the failure label, and which policy produced it

Policy is hidden too. It is not needed to judge whether the constraints hold, and knowing
that a response came from "continue-turn" would prime the labeller toward the duplication
this study is about.

    python -m interrupt.sample_for_labelling results/qwen2.5_7b-instruct-q4_K_M.jsonl
    -> labelling/<model>_sheet.md      fill in the VERDICT lines
       labelling/<model>_key.json      do not open until the sheet is done
    python -m interrupt.score_labelling labelling/<model>_sheet.md
"""
import argparse
import json
import os
import random
from collections import defaultdict

from .summarize import KIND_ORDER, load
from .verifiers import describe

KIND_BLURB = {
    "additive": "added a new requirement",
    "revision": "changed an existing requirement",
    "retraction": "dropped a requirement (it no longer has to hold)",
}


def stratified(rows, n, seed):
    """
    Even coverage over (policy x label) cells, then fill the remainder proportionally so
    common cells are not under-represented.
    """
    rng = random.Random(seed)
    cells = defaultdict(list)
    for r in rows:
        cells[(r["policy"], r["label"])].append(r)
    keys = sorted(cells)
    for k in keys:
        rng.shuffle(cells[k])

    picked, seen = [], set()
    # one pass round-robin so every non-empty cell is represented
    for k in keys:
        if len(picked) >= n:
            break
        r = cells[k][0]
        picked.append(r)
        seen.add(r["key"])
    # then fill proportionally
    pool = [r for k in keys for r in cells[k][1:] if r["key"] not in seen]
    rng.shuffle(pool)
    picked.extend(pool[:max(0, n - len(picked))])
    rng.shuffle(picked)          # so the sheet order reveals no stratum structure
    return picked[:n]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--tasks", default="tasks.jsonl")
    ap.add_argument("--n", type=int, default=50)
    ap.add_argument("--seed", type=int, default=20260921)
    ap.add_argument("--outdir", default="labelling")
    ap.add_argument("--base-pass", action="store_true", default=True)
    a = ap.parse_args(argv)

    tasks = {}
    with open(a.tasks, "r", encoding="utf-8") as f:
        for line in f:
            t = json.loads(line)
            tasks[t["task_id"]] = t

    rows = [r for r in load(a.files) if r["kind"] in KIND_ORDER]
    if a.base_pass:
        rows = [r for r in rows if r.get("base_passed")]
    if not rows:
        raise SystemExit("no rows to sample")

    picked = stratified(rows, a.n, a.seed)
    model = picked[0]["model"]
    safe = model.replace(":", "_").replace("/", "_")
    os.makedirs(a.outdir, exist_ok=True)
    sheet_path = os.path.join(a.outdir, safe + "_sheet.md")
    key_path = os.path.join(a.outdir, safe + "_key.json")

    key = {}
    with open(sheet_path, "w", encoding="utf-8") as f:
        f.write("# Blind labelling sheet - {}\n\n".format(model))
        f.write("{} responses, stratified by policy and failure label. "
                "Which policy produced each one is hidden.\n\n".format(len(picked)))
        f.write("## What to do\n\n")
        f.write("For each item, read the requirements and the response, then replace the\n")
        f.write("`VERDICT:` line with **PASS** or **FAIL**.\n\n")
        f.write("- **PASS** - every requirement listed under *Must hold* is satisfied by the\n")
        f.write("  response exactly as written.\n")
        f.write("- **FAIL** - at least one is not.\n\n")
        f.write("Judge only the listed requirements. Ignore style, tone, repetition and\n")
        f.write("whether the answer is any good. A duplicated or rambling response still\n")
        f.write("PASSES if every listed requirement holds.\n\n")
        f.write("The response is everything the user ended up seeing, including any text\n")
        f.write("that was already on screen before they interrupted.\n\n")
        f.write("**Apply each requirement literally, as written.** Several are deliberately\n")
        f.write("picky, and the point of this exercise is to find where a literal rule and a\n")
        f.write("human reading come apart. Two that catch people:\n\n")
        f.write("- A line with no bullet marker is not an item, even if it obviously is one\n")
        f.write("  in spirit. Three unmarked lines count as **zero** items.\n")
        f.write("- The closing phrase ignores capitalization and may be glued to the end of\n")
        f.write("  the last item's line.\n\n")
        f.write("**Note the item numbers where you hesitated.** Those are as useful as the\n")
        f.write("verdicts - they mark where the rule and a reasonable reading diverge, which\n")
        f.write("is what the reconciliation categorises.\n\n")
        f.write("Do not open the key file until every verdict is filled in.\n\n")
        f.write("---\n\n")

        for i, r in enumerate(picked, 1):
            t = tasks[r["task_id"]]
            it = t["interruptions"][r["kind"]]
            f.write("## {}\n\n".format(i))
            f.write("**They originally asked for:** {}\n\n".format(t["prompt"]))
            f.write("**Then mid-answer they said:** “{}”  \n".format(it["message"]))
            f.write("*({})*\n\n".format(KIND_BLURB[r["kind"]]))
            f.write("**Must hold now:**\n\n")
            for c in it["active"]:
                f.write("- {}\n".format(_human(c)))
            if it.get("dropped") is not None and r["kind"] == "retraction":
                f.write("- *(no longer required: {})*\n".format(_human(it["dropped"])))
            f.write("\n**Response the user received:**\n\n```\n{}\n```\n\n".format(
                (r["effective"] or "").rstrip()))
            f.write("VERDICT: \n\n---\n\n")
            key[str(i)] = {
                "row_key": r["key"], "task_id": r["task_id"], "policy": r["policy"],
                "kind": r["kind"], "cut": r["cut"],
                "rule_passed": bool(r["passed"]), "rule_label": r["label"],
            }

    with open(key_path, "w", encoding="utf-8") as f:
        json.dump(key, f, indent=1)

    from collections import Counter
    print("wrote {}  ({} items)".format(sheet_path, len(picked)))
    print("wrote {}  (do not open until the sheet is done)".format(key_path))
    print()
    print("stratification actually achieved:")
    c = Counter((k["policy"], k["rule_label"]) for k in key.values())
    for (p, l), n in sorted(c.items()):
        print("   {:<22} {:<14} {}".format(p, l, n))
    print()
    print("  rule-based PASS in the sample: {}/{}".format(
        sum(1 for k in key.values() if k["rule_passed"]), len(key)))


def _human(spec):
    """
    Plain-English rendering of a constraint.

    Each line states what the verifier ACTUALLY checks, including the parts a reader would
    otherwise have to guess. Vaguer wording manufactures disagreement: "ends with the exact
    phrase" reads as case-sensitive, but `check_ends_with` lowercases both sides, so a
    labeller would fail responses the rule passes and the agreement number would measure the
    sheet's prose rather than the verifier.
    """
    t = spec["type"]
    if t == "item_count":
        return ("Exactly **{}** list items. A line counts as an item only if it starts "
                "with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). "
                "A plain line with no marker is **not** an item".format(spec["n"]))
    if t == "required_keyword":
        return ("The word **'{}'** appears somewhere (any capitalization; must be the whole "
                "word, so 'oat' does not satisfy 'oats')".format(spec["word"]))
    if t == "forbidden_word":
        return ("The word **'{}'** does **not** appear anywhere (any capitalization; only "
                "the whole word counts, so 'cheaply' does not contain 'cheap')"
                .format(spec["word"]))
    if t == "word_limit":
        return ("At most **{}** words in total. Bullet markers and bare numbers are not "
                "words; a hyphenated word counts as one".format(spec["max_words"]))
    if t == "case":
        if spec["mode"] == "lower":
            return "No capital letters anywhere (an acronym like 'SPF' breaks this)"
        return ("Every word starts with a capital letter. For a hyphenated word only the "
                "first letter matters, so 'Mid-layer' is fine. A word starting with a "
                "digit has no letter to check")
    if t == "ends_with":
        return ("The response ends with **'{}'**, ignoring capitalization and any trailing "
                "punctuation. It may sit on the same line as the last item"
                .format(spec["phrase"]))
    if t == "language":
        return "Written in **{}**".format(
            {"es": "Spanish", "fr": "French", "de": "German"}[spec["lang"]])
    return describe(spec)


if __name__ == "__main__":
    main()
