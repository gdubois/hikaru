"""Merge-tool regression gate: a folded row lands on the right offset, untouched
rows stay byte-identical, and a patch for a row the corpus does not carry is a hard
error (a silent skip would ship an overflowing row)."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools", "shared", "tools"))

import rephasemerge


def _corpus(tmp_path):
    p = tmp_path / "script.tsv"
    p.write_text(
        "# header comment\n"
        "0x100\t20\tjp one\told en one\t0x200\n"
        "\n"
        "0x101\t20\tjp two\told en two\t0x210\n"
        "0x102\t20\tjp three\told en three\t0x220\n",
        encoding="utf-8")
    return p


def _patch(tmp_path, rows):
    p = tmp_path / "rephrase_a.tsv"
    p.write_text("".join("%s\t%s\n" % r for r in rows), encoding="utf-8")
    return p


def test_merge_rewrites_only_patched_offsets(tmp_path):
    corpus = _corpus(tmp_path)
    patch = _patch(tmp_path, [("0x101", "new en two")])
    changed, _ = rephasemerge.merge(str(corpus), {"0x101": (str(patch), "new en two")},
                                    apply=True)
    assert changed == 1
    lines = corpus.read_text(encoding="utf-8").split("\n")
    assert lines[0] == "# header comment"          # comments kept
    assert lines[1] == "0x100\t20\tjp one\told en one\t0x200"   # untouched row verbatim
    assert lines[2] == ""                                         # blank kept
    assert lines[3] == "0x101\t20\tjp two\tnew en two\t0x210"     # patched row
    assert lines[4] == "0x102\t20\tjp three\told en three\t0x220"


def test_identical_en_is_not_a_rewrite(tmp_path):
    corpus = _corpus(tmp_path)
    before = corpus.read_bytes()
    changed, _ = rephasemerge.merge(str(corpus), {"0x100": ("x", "old en one")}, apply=True)
    assert changed == 0
    assert corpus.read_bytes() == before


def test_orphan_offset_is_a_hard_error(tmp_path):
    _corpus(tmp_path)
    (tmp_path / "text").mkdir()
    os.replace(tmp_path / "script.tsv", tmp_path / "text" / "script.tsv")
    patch = _patch(tmp_path, [("0x999", "no such row")])
    with pytest.raises(SystemExit):
        rephasemerge.main([str(patch)], root=str(tmp_path))


def test_duplicate_offset_across_slices_is_a_hard_error(tmp_path):
    p1 = _patch(tmp_path, [("0x100", "from a")])
    p2 = tmp_path / "rephrase_b.tsv"
    p2.write_text("0x100\tfrom b\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        rephasemerge.load_patches([str(p1), str(p2)])