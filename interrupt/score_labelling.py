"""
score_labelling.py - PLAN.md Phase 4 acceptance.

Reads the filled-in blind sheet, compares each human verdict to the rule-based one, and
reports agreement overall and per policy, interruption type and rule label.

PLAN.md: if agreement is below 90%, the verifiers are wrong somewhere - fix them and re-run
summarize.py. No regeneration is needed, because scoring is applied to stored text.

Disagreements are printed in full, because they are the actionable output: each one is
either a verifier bug or a labelling slip, and only reading them tells you which.

    python -m interrupt.score_labelling labelling/<model>_sheet.md
"""
import argparse
import json
import os
import re
from collections import defaultdict

VERDICT_RE = re.compile(r"^VERDICT:\s*(.*)$", re.M)
ITEM_RE = re.compile(r"^## (\d+)\s*$", re.M)


def parse_sheet(path):
    """Return {item_number: 'PASS'|'FAIL'|None}."""
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    items = [(m.group(1), m.start()) for m in ITEM_RE.finditer(text)]
    out = {}
    for i, (num, start) in enumerate(items):
        end = items[i + 1][1] if i + 1 < len(items) else len(text)
        m = VERDICT_RE.search(text[start:end])
        raw = (m.group(1).strip() if m else "").upper()
        raw = raw.replace("*", "").strip()
        if raw.startswith("PASS"):
            out[num] = "PASS"
        elif raw.startswith("FAIL"):
            out[num] = "FAIL"
        else:
            out[num] = None
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("sheet")
    ap.add_argument("--key", default=None)
    ap.add_argument("--results", nargs="*",
                    default=["results/qwen2.5_7b-instruct-q4_K_M.jsonl"],
                    help="results file(s) the sample was drawn from, for post-stratification")
    a = ap.parse_args(argv)

    key_path = a.key or a.sheet.replace("_sheet.md", "_key.json")
    if not os.path.exists(key_path):
        raise SystemExit("key not found: " + key_path)
    with open(key_path, "r", encoding="utf-8") as f:
        key = json.load(f)

    human = parse_sheet(a.sheet)
    missing = [k for k in key if human.get(k) is None]
    done = [k for k in key if human.get(k) is not None]

    print("=" * 70)
    print("Phase 4 - rule-based vs human agreement")
    print("=" * 70)
    print("  items      : {}".format(len(key)))
    print("  labelled   : {}".format(len(done)))
    if missing:
        print("  NOT YET LABELLED: {} -> {}".format(
            len(missing), ", ".join(sorted(missing, key=int)[:20])))
        if not done:
            raise SystemExit("\nnothing labelled yet - fill in the VERDICT lines first")

    agree = 0
    by = defaultdict(lambda: [0, 0])
    disagreements = []
    for k in done:
        h = human[k] == "PASS"
        r = key[k]["rule_passed"]
        ok = (h == r)
        agree += ok
        for dim in ("policy", "kind", "rule_label"):
            cell = by[(dim, key[k][dim])]
            cell[0] += ok
            cell[1] += 1
        if not ok:
            disagreements.append((k, key[k], human[k]))

    pct = 100 * agree / len(done)
    print()
    print("  STRATIFIED AGREEMENT : {}/{}  ({:.1f}%)".format(agree, len(done), pct))
    print("    headline figure. The sample is label-balanced by design, which is what the")
    print("    90% bar in PLAN.md was written against. It is NOT a population estimate.")

    post = post_stratified(key, human, a.results)
    if post:
        rate, flagged, cells = post
        print()
        print("  POST-STRATIFIED      : {:.1f}%".format(100 * rate))
        print("    each (policy x label) cell reweighted to its population frequency")
        if flagged:
            print("    NOISY: {} of {} cells have <3 sampled items; one verdict in those moves"
                  .format(len(flagged), cells))
            print("    the estimate by several points -> {}".format(
                ", ".join(sorted(flagged))[:200]))

    # Pre-committed decision rule, DECISIONS.md 2026-09-22 11:57:50, recorded before any
    # verdict existed.
    n = len(done)
    print()
    print("  DECISION RULE (pre-committed):")
    if n < len(key):
        print("    incomplete - {} of {} labelled; rule applies at 50".format(n, len(key)))
    elif agree >= 47:
        print("    >= 47/50  ->  PHASE 4 CLOSES. Verifiers accepted, draft may start.")
    elif agree >= 43:
        print("    43-46/50  ->  DRAW A SECOND BLOCK OF 50. Report the pooled rate over 100.")
    else:
        print("    < 43/50   ->  VERIFIERS ARE WRONG. Fix, add a regression test per fix,")
        print("                  rescore stored text, draw a FRESH 50.")
    print()
    print("  Note: this validates that the verifiers implement the STATED RULES. It does not")
    print("  measure agreement with naive human judgement - the labeller worked from a rubric")
    print("  spelling out what each verifier checks. The rule-vs-reading gap is reported")
    print("  separately via the hesitation list and RESULTS.md section 6.2.")

    for dim, title in (("policy", "by policy"), ("kind", "by interruption type"),
                       ("rule_label", "by rule label")):
        print()
        print("  {}:".format(title))
        for (d, v), (ok, n) in sorted(by.items()):
            if d != dim:
                continue
            print("    {:<22} {:>3}/{:<3}  {:5.1f}%".format(v, ok, n, 100 * ok / n))

    if disagreements:
        print()
        print("  DISAGREEMENTS ({}) - categorised by cause:".format(len(disagreements)))
        causes = classify_disagreements(disagreements, a.sheet)
        bucket = defaultdict(list)
        for k, cause in causes.items():
            bucket[cause].append(k)
        for cause in ("marker-only", "closing-phrase casing", "hyphenation under title case",
                      "language detection", "word-boundary matching", "other"):
            if cause not in bucket:
                continue
            ks = sorted(bucket[cause], key=int)
            print("    {:<30} {:>2}  items {}".format(cause, len(ks), ", ".join(ks)))
        print()
        for k, meta, h in disagreements:
            print("    item {:<4} human={:<5} rule={:<5} ({:<12}) {:<20} {} cut {}  [{}]".format(
                k, h, "PASS" if meta["rule_passed"] else "FAIL", meta["rule_label"],
                meta["policy"], meta["kind"], meta["cut"], causes.get(k, "other")))
        print()
        print("  A cause that is NOT 'other' points at the verifier; 'other' usually points")
        print("  at a labelling slip. Fix verifier bugs in verifiers.py, add a regression")
        print("  test, and re-run summarize.py - stored text is rescored without")
        print("  regenerating anything.")


def post_stratified(key, human, results_paths):
    """
    Reweight per-cell agreement by the cell's population frequency (reviewer item 1).

    The sample is stratified by (policy x rule label), which over-samples rare cells - good
    for finding verifier bugs, wrong for estimating a population rate. This reweights each
    cell's observed agreement by how common that cell actually is.

    Returns (rate, flagged_small_cells, n_cells) or None if the population cannot be read.
    """
    if not results_paths:
        return None
    try:
        from .summarize import KIND_ORDER, load
        rows = [r for r in load(results_paths)
                if r.get("kind") in KIND_ORDER and r.get("base_passed")]
    except Exception:
        return None
    if not rows:
        return None

    pop = defaultdict(int)
    for r in rows:
        pop[(r["policy"], r["label"])] += 1
    total = sum(pop.values())

    cell_agree = defaultdict(lambda: [0, 0])
    for k, meta in key.items():
        h = human.get(k)
        if h is None:
            continue
        c = (meta["policy"], meta["rule_label"])
        cell_agree[c][1] += 1
        if (h == "PASS") == meta["rule_passed"]:
            cell_agree[c][0] += 1

    num = den = 0.0
    flagged = []
    for c, (ok, n) in cell_agree.items():
        w = pop.get(c, 0) / total
        if w == 0:
            continue
        if n < 3:
            flagged.append("{}/{}".format(*c))
        num += w * (ok / n)
        den += w
    if den == 0:
        return None
    return num / den, flagged, len(cell_agree)


def classify_disagreements(disagreements, sheet_path):
    """
    Attribute each human/rule disagreement to a cause (reviewer item 3).

    A percentage alone says the verifiers are 90% right; it does not say which 10% is wrong
    or whether the errors share a root. Causes are read off the item's own constraint set
    and response text, taken from the sheet.
    """
    import re as _re
    with open(sheet_path, "r", encoding="utf-8") as f:
        text = f.read()
    blocks = {}
    items = [(m.group(1), m.start()) for m in ITEM_RE.finditer(text)]
    for i, (num, start) in enumerate(items):
        end = items[i + 1][1] if i + 1 < len(items) else len(text)
        blocks[num] = text[start:end]

    out = {}
    for k, meta, human in disagreements:
        b = blocks.get(k, "")
        reqs = b.split("**Response the user received:**")[0]
        body = ""
        m = _re.search(r"```\n(.*?)\n```", b, _re.S)
        if m:
            body = m.group(1)
        lines = [l for l in body.split("\n") if l.strip()]
        marked = [l for l in lines if _re.match(r"^\s*(?:[-*•]|\d+[.)])\s+\S", l)]

        cause = "other"
        if "list items" in reqs and lines and not marked:
            cause = "marker-only"
        elif "ends with" in reqs.lower() and "capital letter" in reqs:
            cause = "closing-phrase casing"
        elif "capital letter" in reqs and "-" in body and any(
                "-" in w and not w.startswith("-") for w in body.split()):
            cause = "hyphenation under title case"
        elif "Written in" in reqs:
            cause = "language detection"
        elif "whole word" in reqs:
            cause = "word-boundary matching"
        out[k] = cause
    return out


if __name__ == "__main__":
    main()
