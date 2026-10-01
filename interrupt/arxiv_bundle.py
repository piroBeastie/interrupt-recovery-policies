"""
arxiv_bundle.py -- assemble the arXiv submission from a clean folder.

arXiv compiles the source itself, so the bundle must contain everything the build needs and
nothing it does not: no .aux, no .log, no .synctex, no editor backups, and no comments that
were never meant for a reader. It must also carry main.bbl, because arXiv does not run BibTeX.

Comments are stripped because ours are working notes -- they name defects we found, argue with
earlier drafts, and point at internal files. They were useful during writing and have no place
in a public source package. The originals stay in the repository.

Run:  python -m interrupt.arxiv_bundle
Then: cd dist/arxiv && pdflatex main && pdflatex main    (to prove it builds clean)
"""
import io
import os
import re
import shutil

OUT = "dist/arxiv"
NEEDED_TEX = ["main.tex", "intro.tex", "related_work.tex", "testbed.tex", "policies.tex",
              "results.tex", "mechanism.tex", "prose.tex", "conclusion.tex", "appendix.tex"]
NEEDED_OTHER = ["references.bib", "main.bbl", "acl.sty", "acl_natbib.bst"]
FIGDIR = "figures"


def strip_comments(text):
    """
    Remove LaTeX comments, preserving escaped \\% and keeping line structure.

    A comment line is dropped entirely; a trailing comment is cut at the % and the newline
    kept, because removing the newline would silently join two lines of source.
    """
    out = []
    for line in text.split("\n"):
        if line.lstrip().startswith("%"):
            continue
        # find the first unescaped %
        cut = None
        for i, ch in enumerate(line):
            if ch == "%" and (i == 0 or line[i - 1] != "\\"):
                cut = i
                break
        if cut is not None:
            line = line[:cut].rstrip()
            if not line:
                continue
        out.append(line)
    # collapse runs of blank lines left behind by stripped comment blocks
    text = "\n".join(out)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip() + "\n"


def main(argv=None):
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, FIGDIR), exist_ok=True)

    missing = []
    for f in NEEDED_TEX:
        src = os.path.join("paper", f)
        if not os.path.exists(src):
            missing.append(f)
            continue
        text = io.open(src, encoding="utf-8").read()
        io.open(os.path.join(OUT, f), "w", encoding="utf-8", newline="\n").write(
            strip_comments(text))
    for f in NEEDED_OTHER:
        src = os.path.join("paper", f)
        if not os.path.exists(src):
            missing.append(f)
            continue
        shutil.copy2(src, os.path.join(OUT, f))

    figs = 0
    for f in sorted(os.listdir(os.path.join("paper", FIGDIR))):
        if f.endswith(".pdf"):
            shutil.copy2(os.path.join("paper", FIGDIR, f),
                         os.path.join(OUT, FIGDIR, f))
            figs += 1

    total = 0
    for root, _, files in os.walk(OUT):
        for f in files:
            total += os.path.getsize(os.path.join(root, f))

    print("bundle: {}".format(OUT))
    print("  .tex files  : {}  (comments stripped)".format(
        len([f for f in NEEDED_TEX if os.path.exists(os.path.join(OUT, f))])))
    print("  figures     : {}".format(figs))
    print("  support     : {}".format(
        ", ".join(f for f in NEEDED_OTHER if os.path.exists(os.path.join(OUT, f)))))
    print("  total size  : {:.1f} MB".format(total / 1048576))
    if missing:
        print("  !! MISSING  : {}".format(", ".join(missing)))
        print("     main.bbl is produced by running bibtex in paper/ first.")
        return 1
    # a stripped file that still contains a comment marker means strip_comments has a hole
    for f in NEEDED_TEX:
        p = os.path.join(OUT, f)
        if not os.path.exists(p):
            continue
        for i, line in enumerate(io.open(p, encoding="utf-8"), 1):
            for j, ch in enumerate(line):
                if ch == "%" and (j == 0 or line[j - 1] != "\\"):
                    print("  !! {} line {} still has a comment marker".format(f, i))
                    return 1
    print("  no unescaped % remains in any stripped file")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
