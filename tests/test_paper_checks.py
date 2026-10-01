"""
Tests for the paper-consistency checks.

These exist because both checks were added in response to a real defect that had already
reached a file, and a check written after the fact is worth little unless its behaviour is
pinned:

  * the number checker originally matched substrings, so a stale "6.8" was accepted because
    the canonical output happened to contain "16.8"; it reported results.tex clean while a
    pre-fix figure sat in it.
  * the unescaped-% check was added after a fill script wrote "96.3%" into a table cell.
    LaTeX reads that as a comment, swallows the rest of the row, and still typesets -- the
    column just disappears, with no error anywhere.
"""
import io
import os
import tempfile

from interrupt.check_paper_numbers import (broken_row_ends, canonical_numbers, paper_numbers,
                                           unescaped_percent)


def _write(text, name="probe.tex"):
    d = tempfile.mkdtemp()
    p = os.path.join(d, name)
    io.open(p, "w", encoding="utf-8", newline="\n").write(text)
    return p


# ------------------------------------------------------------------ unescaped_percent

def test_flags_a_percent_sign_in_content():
    """The exact defect: a figure written as 96.3% instead of 96.3\\%."""
    p = _write("row & 96.3% & next \\\\\n")
    assert [l for l, _ in unescaped_percent(p)] == [1]


def test_allows_a_correctly_escaped_percent():
    p = _write("row & 96.3\\% & next \\\\\n")
    assert unescaped_percent(p) == []


def test_allows_a_whole_line_comment():
    p = _write("% this entire line is a comment\n")
    assert unescaped_percent(p) == []


def test_allows_a_trailing_macro_comment():
    """`\\newcommand{...}  % note` is legitimate and must not be flagged."""
    p = _write("\\newcommand{\\pending}[1]{#1}  % swap for red while filling\n")
    assert unescaped_percent(p) == []


def test_reports_every_offending_line_once():
    p = _write("a & 1.5% \\\\\nb & ok \\\\\nc & 2.5% and 3.5% \\\\\n")
    assert [l for l, _ in unescaped_percent(p)] == [1, 3]


# ------------------------------------------------------------------ number extraction

def test_thousands_separator_is_normalised():
    """LaTeX writes 15{,}750; it must be read as one number, not as 15 and 750."""
    p = _write("n = 15{,}750 rows\n")
    vals = [v for _, v in paper_numbers(p)]
    assert "15750" in vals
    assert "750" not in vals


def test_comment_lines_are_not_scanned_for_numbers():
    p = _write("% a comment mentioning 99999\ntext with 42\n")
    assert [v for _, v in paper_numbers(p)] == ["42"]


def test_exponents_are_not_read_as_figures():
    """$10^{-13}$ is notation; it must not contribute a bogus 13 to be checked."""
    p = _write("agreement to $10^{-13}$ here\n")
    assert "13" not in [v for _, v in paper_numbers(p)]


def test_matching_is_on_number_boundaries_not_substrings():
    """
    The regression that let a stale figure through: 6.8 must NOT be considered present just
    because the canonical output contains 16.8.
    """
    c = _write("value 16.8 and 36.8 appear here\n", name="canon.txt")
    canon = canonical_numbers(c)
    assert "16.8" in canon
    assert "6.8" not in canon


# ------------------------------------------------------------------ broken_row_ends

BAD = "a & b " + "\\" + "\n"            # row terminated by ONE backslash -- the defect
GOOD = "c & d " + "\\\\" + "\n"         # row terminated correctly


def _tabular(rows):
    return r"\begin{tabular}{ll}" + "\n" + rows + r"\end{tabular}" + "\n"


def test_flags_a_row_ending_in_one_backslash():
    """
    The defect: a heredoc collapsed every row terminator from two backslashes to one in an
    appended table. LaTeX read the rows as unterminated, the tabular fell apart, and the
    numeric checker passed the file anyway because it validates figures, not syntax.
    """
    p = _write(_tabular(BAD + GOOD))
    assert [l for l, _ in broken_row_ends(p)] == [2]


def test_allows_a_correctly_terminated_row():
    p = _write(_tabular(GOOD + GOOD))
    assert broken_row_ends(p) == []


def test_ignores_a_lone_backslash_outside_a_tabular():
    p = _write("some text & more " + "\\" + "\n")
    assert broken_row_ends(p) == []


def test_ignores_rows_without_a_column_separator():
    r"""\midrule and friends end without an & and must not be flagged."""
    p = _write(_tabular("\\midrule\n" + GOOD))
    assert broken_row_ends(p) == []
