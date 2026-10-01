"""
check_paper_numbers.py -- every number in the paper must appear in the canonical output.

Run:  python -m interrupt.check_paper_numbers

This exists because the paper text drifted away from `interrupt.canonical` twice without
anyone noticing: once when the inline pass was re-run with the system prompt and the prose was
not regenerated, and once when a third model silently disabled a whole analysis section. The
rule the project already had -- "canonical is the only source of paper numbers" -- had no
enforcement, so this is the enforcement.

A NOTE ON THE MATCHING, because the first version of this check was too weak to catch a real
error. It tested `value in canonical_text`, a plain substring test, so the stale figure "6.8"
was silently accepted because the canonical output happens to contain "16.8" and "36.8". That
let a pre-fix Delta_acc survive a check that reported the file clean. Matching is now on
NUMBER BOUNDARIES: a figure counts as found only when it appears as a complete number, not as
a fragment of a longer one.

Numbers that legitimately do not come from canonical live in ALLOW below, each with the reason
it is there. That list is meant to stay short and to be argued with.
"""
import argparse
import io
import os
import re

# The paper rests on TWO canonical populations: the list stratum and the prose stratum. A
# figure is acceptable if it appears in EITHER, because prose.tex legitimately quotes
# prose-stratum values that cannot appear in the list output, and vice versa.
CANON = ["results/canonical_3models.txt", "results/canonical_prose.txt"]
PAPER = "paper"

# Figures that are legitimately not canonical outputs. Each entry must say why, because an
# unexplained entry here is indistinguishable from a number nobody checked.
ALLOW = {
    "20.4": "the PRE-FIX H4 value, quoted deliberately in the confound disclosure",
    "6.8":  "the PRE-FIX qwen Delta_acc, quoted only where the correction is being described",
    "34.8": "from continue_adapt_yield (cited paper, not our measurement)",
    "68.2": "from continue_adapt_yield (cited paper, not our measurement)",
    "60":   "from lrm_interruptible (cited paper: 'up to 60% degradation')",
    "40.2": "from echochain (cited paper)",
    "50":   "from echochain (cited paper: 'no system exceeds 50%')",
    "28":   "from activation_steering (cited paper)",
    "45":   "from activation_steering (cited paper)",
    "44.3": "from eager (cited paper, Table III)",
    "15.0": "from eager (cited paper, Table III)",
    "19200": "300 tasks x (1 base + 3 types x 3 cuts x 7 policies) -- DISTINCT cells, as "
             "distinct from the 19,500 generations the two passes produce",
    "16500": "rows in the six-policy main pass, per model",
    "3000":  "rows in the continue-inline pass, per model",
    "245":   "base-pass count of the superseded NOSYS inline file; quoted in the testbed "
             "section to explain why the base-pass restriction is defined from one pass only",
    "64900": "58,500 (list) + 6,400 (prose); both addends are printed by canonical as "
             "'generations in these files' in their respective outputs",
    "87":   "a rounded-DOWN bound, not a canonical figure: the lowest qwen prose effective "
             "rate is continue-inline at 87.7%, so 'every policy above 87%' is true and is "
             "the saturation statement that replaced the old sensitivity-floor wording",
    "66":   "sample size of continue_adapt_yield's 68.2/34.8 figures: 66 collaborative pairs",
    "67":   "from patients_cut_in: the apology marker moves recovery by up to 67 points",
    "66.7": "from patients_cut_in marker ablation (Gemini 2.5 Flash, before)",
    "76.7": "from patients_cut_in marker ablation (GPT-5.4 mini, after)",
    "10.0": "half of canonical's 19.9 retracted words; one division, stated in the text",
    "92.4": "marker-relaxed ceiling -- now printed by canonical, kept here for older drafts",
    "58":   "rounded from 173/300; the exact fraction is stated inline at every use",
    "21":   "size in tokens of the model-file system prompt, measured during template validation",

    # Environment and provenance, from testbed.tex. These describe the apparatus, not a
    # result, so canonical has no opinion about them; each is checked against the machine or
    # the run logs instead.
    "0.34": "Ollama minor version the runs were pinned to",
    "4060": "GPU model (RTX 4060)",
    "600":  "num_predict for the llama re-run",
    "19500": "generations in the 1.5B chain (16,500 main + 3,000 inline)",
    "240":  "chat-template reconstruction checks on qwen, all passing",
    "190":  "chat-template reconstruction checks on llama, all passing",
    "266":  "longest prompt in tokens, qwen",
    "384":  "longest prompt in tokens, llama",
    "4096": "num_ctx",
    "100.00": "template reconstruction agreement, percent",
    "98.0": "Phase 4 human validation, 49/50",
    "99.7": "share of rows stamped 100% GPU",
    "1.27": "seconds per generation, mean",
}

# Structural integers and identifiers that are not measurements at all.
STRUCTURAL = set("0 1 2 3 4 5 6 7 8 9 10 11 12 15 16 20 24 25 27 30 43 50 95 100 300 "
                 "2023 2025 2026 2604 2606 2609 2608 2507 2311 2509 2510 16456 19595 "
                 "00892 11713 11386 00078 00491 07911 02833 13117 13831 29241 "
                 "1 2 3 4 5 6 7".split())

NUM = re.compile(r"\d[\d,]*\.\d+|\d[\d,]*")


def canonical_numbers(path):
    """Every number in the canonical output, as a set of normalised strings."""
    text = io.open(path, encoding="utf-8").read()
    out = set()
    for m in NUM.finditer(text):
        out.add(m.group(0).replace(",", ""))
    return out


def canonical_numbers_by_model(paths):
    """
    Numbers grouped by the model whose canonical block they appear in.

    Canonical prints one block per model, each headed "### <model> ...". A figure quoted in a
    paragraph that names exactly one model should appear in that model's blocks; quoting a
    llama figure as a qwen one is a real error class that the global match cannot see.
    """
    out = {}
    current = None
    for path in paths:
        if not os.path.exists(path):
            continue
        for line in io.open(path, encoding="utf-8"):
            if line.startswith("### "):
                current = None
                for m in MODEL_NAMES:
                    if m in line:
                        current = m
                        break
            if current:
                for mm in NUM.finditer(line):
                    out.setdefault(current, set()).add(mm.group(0).replace(",", ""))
    return out


MODEL_NAMES = ["qwen2.5:7b", "llama3.1:8b", "qwen2.5:1.5b"]


def models_named_near(lines, lineno):
    """
    Which models the PARAGRAPH containing `lineno` names.

    Scoped to the blank-line-delimited block, not a fixed window. A fixed window crossed
    paragraph boundaries and attributed 1.5B figures to qwen because an adjacent sentence
    mentioned qwen -- 38 false positives on the first run.

    A block naming two or more models is a comparison and is not scoped at all; only a block
    naming exactly one is checked against that model.
    """
    i = lineno - 1
    lo = i
    while lo > 0 and lines[lo - 1].strip():
        lo -= 1
    hi = i
    while hi < len(lines) - 1 and lines[hi + 1].strip():
        hi += 1
    text = " ".join(lines[lo:hi + 1])
    return sorted({m for m in MODEL_NAMES if m in text})


def unescaped_percent(path):
    """
    Lines containing a literal % that LaTeX will read as a comment.

    Whole-line comments are fine, and so is a deliberate trailing comment after a macro
    definition. The hazard is specifically a PERCENT SIGN in content -- a figure written as
    "96.3%" instead of "96.3\\%" -- which comments out the rest of the row and silently
    deletes a table column. So the test is a % directly following a digit, which is what that
    mistake always looks like and what a real comment never does.

    Returns (lineno, text) for each offending line.
    """
    out = []
    for i, line in enumerate(io.open(path, encoding="utf-8"), 1):
        if line.lstrip().startswith("%"):
            continue
        body = line.rstrip("\n")
        for j, ch in enumerate(body):
            if ch == "%" and j > 0 and body[j - 1].isdigit():
                out.append((i, body.strip()[:80]))
                break
    return out


def broken_row_ends(path):
    """
    Table rows ending in a single backslash instead of \\.

    A heredoc collapsed every row terminator in one appended table; LaTeX then read the rows
    as unterminated and the tabular fell apart. The numeric checker passed the file happily,
    because it validates figures rather than syntax -- only a PDF build caught it, which is
    slow and was not being run.

    A line inside a tabular that contains an & and ends with exactly one backslash is
    unambiguous: no legitimate LaTeX looks like that.
    """
    out = []
    in_tab = False
    for i, line in enumerate(io.open(path, encoding="utf-8"), 1):
        if line.lstrip().startswith("%"):
            continue
        if r"\begin{tabular}" in line:
            in_tab = True
        if r"\end{tabular}" in line:
            in_tab = False
        body = line.rstrip("\r\n")
        if in_tab and "&" in body and body.endswith("\\") and not body.endswith(r"\\"):
            out.append((i, body.strip()[:80]))
    return out


def paper_numbers(path):
    """Every number in a .tex file, skipping comment lines, with its line number."""
    out = []
    for i, line in enumerate(io.open(path, encoding="utf-8"), 1):
        if line.lstrip().startswith("%"):
            continue
        # LaTeX writes thousands as 15{,}750; normalise before extracting.
        clean = line.replace("{,}", ",")
        # Exponents are notation, not measurements: $10^{-13}$ and $p < 10^{-4}$ would
        # otherwise contribute a bogus "13" and "4" for the checker to complain about.
        clean = re.sub(r"10\^\{-?\d+\}", "", clean)
        for m in NUM.finditer(clean):
            out.append((i, m.group(0).replace(",", "")))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--canonical", action="append", default=None,
                    help="canonical output file; repeatable. Defaults to the list and "
                         "prose populations.")
    ap.add_argument("--paper", default=PAPER)
    ap.add_argument("files", nargs="*", help="specific files; default is every paper/*.tex")
    a = ap.parse_args(argv)

    sources = a.canonical or CANON
    if not all(isinstance(p, str) for p in sources):
        sources = [sources]
    if all(not os.path.exists(p) for p in sources):
        raise SystemExit("no canonical output found; run:\n"
                         "  python -m interrupt.canonical > {}".format(sources[0]))
    canon = set()
    by_model = canonical_numbers_by_model(sources)
    used = []
    for p in sources:
        if os.path.exists(p):
            canon |= canonical_numbers(p)
            used.append(p)
        else:
            print("note: {} absent; not checked against it".format(p))

    # appendix.tex is GENERATED from interrupt/tasks.py and interrupt/prose.py, not from
    # canonical, and it describes the task set rather than the results. It carries its own
    # guarantee -- regenerate it and it is correct by construction -- so checking it against
    # canonical would only ever produce false alarms.
    GENERATED = {"appendix.tex"}
    files = a.files or sorted(
        os.path.join(a.paper, f) for f in os.listdir(a.paper)
        if f.endswith(".tex") and f not in GENERATED)

    # An unescaped % is a LaTeX comment: it silently swallows the rest of the line, and a
    # truncated table row still typesets, so nothing complains. This was introduced once by a
    # script that wrote "96.3%" into a table cell while filling figures from canonical, which
    # would have deleted a column from the rendered table without any error.
    total_unescaped = 0
    for f in files:
        rows = broken_row_ends(f)
        if rows:
            total_unescaped += len(rows)
            print("{}: {} table row(s) ending in a single backslash".format(f, len(rows)))
            for lineno, text in rows:
                print("    line {:<5} {}".format(lineno, text))
        hits = unescaped_percent(f)
        if hits:
            total_unescaped += len(hits)
            print("{}: {} unescaped % (LaTeX comment -- truncates the line)".format(
                f, len(hits)))
            for lineno, text in hits:
                print("    line {:<5} {}".format(lineno, text))

    # Model scoping is ADVISORY, not a gate.
    #
    # It flags a figure whose enclosing paragraph names exactly one model when the figure is
    # absent from that model's canonical blocks. Measured on this paper it produced 13 flags,
    # all false: a paragraph that names a model in a CONTRAST clause ("where on qwen2.5:7b the
    # two are indistinguishable") is not a paragraph reporting that model's numbers, and no
    # text-proximity rule separates the two. A gate at that false-positive rate would be
    # ignored within a week, which is worse than the weaker check. So it prints for a human to
    # scan and does not affect the exit status.
    advisory = []
    total_bad = 0
    for f in files:
        bad = []
        raw_lines = io.open(f, encoding="utf-8").read().split("\n")
        for lineno, v in paper_numbers(f):
            if v in STRUCTURAL or v in ALLOW:
                continue
            if v in canon:
                # Model scoping: if the surrounding paragraph names exactly one model, the
                # figure must appear in THAT model's canonical blocks. Narrows the global
                # match, which has twice accepted a stale figure that merely coincided with
                # an unrelated one.
                named = models_named_near(raw_lines, lineno)
                if len(named) == 1 and by_model.get(named[0]):
                    if v not in by_model[named[0]]:
                        advisory.append((f, lineno, v, named[0]))
                continue
            # A trailing-zero difference is not a discrepancy: 32.70 == 32.7.
            try:
                if any(abs(float(v) - float(c)) < 1e-9 for c in canon
                       if c.replace(".", "").isdigit()):
                    continue
            except ValueError:
                pass
            bad.append((lineno, v))
        if bad:
            total_bad += len(bad)
            print("{}: {} figure(s) not in canonical".format(f, len(bad)))
            for lineno, v in bad:
                print("    line {:<5} {}".format(lineno, v))
        else:
            print("{}: clean".format(f))

    if advisory:
        print()
        print("ADVISORY -- model scoping (not a failure; expect false positives on")
        print("paragraphs that name a model only in a contrast clause):")
        for f, ln, v, m in advisory:
            print("    {}:{:<5} {:<8} absent from the {} blocks".format(
                os.path.basename(f), ln, v, m))

    print()
    if total_bad:
        print("FAIL: {} figure(s) do not appear in {}.".format(total_bad, " or ".join(used)))
        print("Either regenerate the text from canonical, or add the value to ALLOW with a"
              " reason.")
        raise SystemExit(1)
    print("PASS: every figure in the paper appears in {}.".format(" or ".join(used)))


if __name__ == "__main__":
    main()
