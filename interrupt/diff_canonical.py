"""
diff_canonical.py -- report every figure that moved between two canonical runs.

Run:  python -m interrupt.diff_canonical results/preBOS/canonical_3models_preBOS.txt \
                                        results/canonical_3models.txt

Written because "the checker passed" cannot answer "what changed". check_paper_numbers
verifies that each figure in the paper exists somewhere in canonical; it is blind to a figure
that moved from 49.2 to something else, because the new value is in canonical too. After a
re-run, the question is not whether the paper matches canonical but WHICH numbers a reader
would now see differently, and that needs a line-by-line comparison of the two outputs.

Alignment is by section header and row label rather than by line number, so a section that
gains or loses a line does not desynchronise everything after it.
"""
import argparse
import io
import re


def parse(path):
    """
    {section: {row_label: [fields]}} from a canonical output file.

    A section starts at a "### " header. A row is any indented line whose first field is a
    stable label; the label plus section is the key, so rows are matched across files even
    when the surrounding text changes.
    """
    out = {}
    section = None
    for line in io.open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        if line.startswith("### "):
            section = line[4:].strip()
            out.setdefault(section, {})
            continue
        if section is None or not line.strip():
            continue
        fields = line.split()
        if not fields:
            continue
        label = fields[0]
        # skip pure prose lines: a row has at least one numeric field
        if not any(re.match(r"^[-+]?[\d.]+%?$", f) for f in fields[1:]):
            continue
        # a repeated label inside one section (e.g. per-model blocks) gets a suffix
        key = label
        n = 2
        while key in out[section] and out[section][key] != fields:
            key = "{}#{}".format(label, n)
            n += 1
        out[section][key] = fields
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("old")
    ap.add_argument("new")
    ap.add_argument("--min-delta", type=float, default=0.0,
                    help="ignore numeric moves smaller than this (default: report all)")
    a = ap.parse_args(argv)

    old, new = parse(a.old), parse(a.new)

    moved, added, removed = [], [], []
    for sec in sorted(set(old) | set(new)):
        o, n = old.get(sec, {}), new.get(sec, {})
        for key in sorted(set(o) | set(n)):
            if key not in o:
                added.append((sec, key, n[key]))
            elif key not in n:
                removed.append((sec, key, o[key]))
            elif o[key] != n[key]:
                moved.append((sec, key, o[key], n[key]))

    print("=" * 78)
    print("CANONICAL DIFF")
    print("  old: {}".format(a.old))
    print("  new: {}".format(a.new))
    print("=" * 78)

    if not (moved or added or removed):
        print("\nNo figure changed.")
        return 0

    if moved:
        print("\nROWS THAT MOVED ({}):".format(len(moved)))
        cur = None
        for sec, key, o, n in moved:
            if sec != cur:
                print("\n  [{}]".format(sec))
                cur = sec
            # show only the fields that actually differ
            diffs = []
            for i in range(max(len(o), len(n))):
                ov = o[i] if i < len(o) else "-"
                nv = n[i] if i < len(n) else "-"
                if ov != nv:
                    diffs.append("{} -> {}".format(ov, nv))
            print("    {:<24} {}".format(key, "   ".join(diffs)))

    if added:
        print("\nROWS ONLY IN THE NEW FILE ({}):".format(len(added)))
        for sec, key, n in added:
            print("    [{}] {}".format(sec, key))
    if removed:
        print("\nROWS ONLY IN THE OLD FILE ({}):".format(len(removed)))
        for sec, key, o in removed:
            print("    [{}] {}".format(sec, key))

    print()
    print("{} moved, {} added, {} removed.".format(len(moved), len(added), len(removed)))
    print("Every moved row is a figure a reader would now see differently. Check each one "
          "against the paper text; check_paper_numbers will NOT catch these, because the new "
          "value is in canonical too.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
