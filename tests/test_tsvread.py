"""tsvread (shared reader): the comment/blank skip and width check the three
corpus tools delegated to it. A wrong skip or a silent width pass would fold
comment rows into the corpus or mis-index a write."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "tools", "shared", "tools"))
import pytest  # noqa: E402
from tsvread import read_rows  # noqa: E402


def test_comments_and_blank_lines_are_skipped_with_one_based_linenumbers(tmp_path):
    p = tmp_path / "c.tsv"
    p.write_text("# header\n\na\tb\nc\td\n", encoding="utf-8")
    assert read_rows(str(p)) == [(3, ["a", "b"]), (4, ["c", "d"])]


def test_width_mismatch_raises_with_line_number(tmp_path):
    # the FIRST offending row is the one reported: line 1 has 2 columns, not line 2
    p = tmp_path / "c.tsv"
    p.write_text("a\tb\nc\td\te\n", encoding="utf-8")
    with pytest.raises(SystemExit) as exc:
        read_rows(str(p), 4)
    assert "line 1" in str(exc.value)


def test_ncols_none_accepts_any_width(tmp_path):
    p = tmp_path / "c.tsv"
    p.write_text("a\tb\tc\n", encoding="utf-8")
    assert read_rows(str(p)) == [(1, ["a", "b", "c"])]