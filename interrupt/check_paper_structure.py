"""
check_paper_structure.py -- structural defects that a numeric check cannot see.

Run:  python -m interrupt.check_paper_structure

`check_paper_numbers` validates the figures that are PRESENT. It is blind to content that
disappeared, and the ACL reformat proved that expensively: a merge script left two literal
"%s" placeholders in a table, LaTeX read them as comments, and the table typeset with a
header and no rows. No error, no overfull box, and the numeric checker passed the file --
because the missing numbers were, by definition, not there to check.

Four checks, each written for a defect that actually reached a build:

  empty tables        a tabular with fewer than MIN_ROWS data rows. The merged prose table
                      shipped with zero.
  orphan captions     a \\caption/\\label whose label is never \\ref'd. A caption nobody
                      points at is usually a caption attached to the wrong table -- which is
                      how the H5 restart-pair table ended up with the cross-model caption.
  bare trailing colon a paragraph ending in ":" immediately before a float. The float moves
                      to the next page and the colon dangles into unrelated text.
  placeholder leftovers  %s, TODO, FIXME, \\pending, XXX surviving into the source.
"""
import argparse
import io
import os
import re

PAPER = "paper"
MIN_ROWS = 2
GENERATED_OK = set()          # nothing is exempt; the appendix is checked too

PLACEHOLDERS = [
    (re.compile(r"(?<!\\)%s(?![a-zA-Z])"), "literal %s placeholder"),
    (re.compile(r"\bTODO\b"), "TODO"),
    (re.compile(r"\bFIXME\b"), "FIXME"),
    (re.compile(r"\bXXX\b"), "XXX"),
    (re.compile(r"\\pending\{"), "unresolved \\pending{}"),
    (re.compile(r"\\needcheck\{"), "unresolved \\needcheck{}"),
]


def strip_comments(lines):
    """Drop comment-only lines but keep numbering, so reports point at real lines."""
    out = []
    for i, line in enumerate(lines, 1):
        out.append((i, "" if line.lstrip().startswith("%") else line))
    return out


def check_tables(path, lines):
    """A tabular must contain at least MIN_ROWS rows that carry actual data."""
    bad = []
    text = [l for _, l in lines]
    i = 0
    while i < len(text):
        if r"\begin{tabular}" in text[i]:
            start = i
            rows = 0
            j = i + 1
            while j < len(text) and r"\end{tabular}" not in text[j]:
                s = text[j].strip()
                # a data row has a column separator, a row terminator, and is not a rule
                # or a spanning subheading
                if ("&" in s and s.endswith(r"\\")
                        and not s.startswith(r"\multicolumn")
                        and "rule" not in s):
                    rows += 1
                j += 1
            # the header row is one of those; require MIN_ROWS beyond it
            if rows - 1 < MIN_ROWS:
                bad.append((lines[start][0], "tabular has {} data row(s)".format(
                    max(0, rows - 1))))
            i = j
        i += 1
    return bad


def check_placeholders(path, lines):
    bad = []
    for ln, line in lines:
        for pat, name in PLACEHOLDERS:
            if pat.search(line):
                bad.append((ln, "{}: {}".format(name, line.strip()[:60])))
    return bad


def check_trailing_colons(path, lines):
    """
    A paragraph ending in ':' immediately before a float.

    The float is placed at the top of a page and the colon is left introducing whatever text
    follows it, which is usually unrelated.
    """
    bad = []
    text = [l for _, l in lines]
    for i, line in enumerate(text):
        s = line.rstrip()
        if not s.endswith(":"):
            continue
        # look ahead past blank lines for a float or a tabular
        j = i + 1
        while j < len(text) and not text[j].strip():
            j += 1
        if j < len(text) and re.match(r"\s*\\begin\{(table\*?|figure\*?|center)\}", text[j]):
            bad.append((lines[i][0], "paragraph ends in ':' before a float"))
    return bad


def check_caption_labels(paths):
    """Every \\label attached to a \\caption should be \\ref'd somewhere."""
    labels, refs = {}, set()
    for p in paths:
        t = io.open(p, encoding="utf-8").read()
        t = "\n".join("" if l.lstrip().startswith("%") else l for l in t.split("\n"))
        for m in re.finditer(r"\\caption\{.*?\}\s*\\label\{([^}]+)\}", t, re.S):
            labels[m.group(1)] = os.path.basename(p)
        for m in re.finditer(r"\\ref\{([^}]+)\}", t):
            refs.add(m.group(1))
    return [(f, k) for k, f in labels.items() if k not in refs]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--paper", default=PAPER)
    ap.add_argument("files", nargs="*")
    a = ap.parse_args(argv)

    files = a.files or sorted(
        os.path.join(a.paper, f) for f in os.listdir(a.paper) if f.endswith(".tex"))

    total = 0
    for p in files:
        raw = io.open(p, encoding="utf-8").read().split("\n")
        lines = strip_comments(raw)
        problems = []
        problems += [(ln, m) for ln, m in check_tables(p, lines)]
        problems += [(ln, m) for ln, m in check_placeholders(p, lines)]
        problems += [(ln, m) for ln, m in check_trailing_colons(p, lines)]
        if problems:
            total += len(problems)
            print("{}: {} structural problem(s)".format(p, len(problems)))
            for ln, m in sorted(problems):
                print("    line {:<5} {}".format(ln, m))
        else:
            print("{}: clean".format(p))

    orphans = check_caption_labels(files)
    if orphans:
        total += len(orphans)
        print()
        print("captions whose label is never referenced ({}):".format(len(orphans)))
        for f, k in orphans:
            print("    {:<18} {}".format(f, k))
        print("    A caption nobody points at is usually attached to the wrong table.")

    print()
    if total:
        print("FAIL: {} structural problem(s).".format(total))
        return 1
    print("PASS: no empty tables, orphan captions, dangling colons or placeholders.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
