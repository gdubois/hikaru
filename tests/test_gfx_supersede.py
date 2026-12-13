"""gfx_supersede.py: folding overlaps must move bytes, not lose them.

A botched fold shows at build time as a drift assert (old side wrong) or on
screen as dead art (the merged window lost a row's bytes). The tests pin: the
merged new side is the earlier window with the later bytes on top, folded rows
really leave the later file, untouched rows stay, and a broken chain exits
without writing.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import gfx_supersede  # noqa: E402


def _write(path, lines):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")


def _rows(path):
    return [tuple(line.rstrip("\n").split("\t")) for line in open(path, encoding="utf-8")
            if line.strip() and not line.startswith("#")]


def test_fold_replaces_the_earlier_new_side(tmp_path):
    sup = tmp_path / "labels.tsv"
    new = tmp_path / "repaint.tsv"
    _write(sup, ["# off\told\tnew", "256\tAA\tBB", "300\tCC\tDD"])
    _write(new, ["# off\told\tnew", "256\tBB\tEE", "400\tFF\t11"])
    folded = gfx_supersede.supersede(str(sup), str(new))
    assert folded == [256]
    # the merged new side is re-emitted lowercase by the fold
    assert _rows(str(sup)) == [("256", "AA", "ee"), ("300", "CC", "DD")]
    assert _rows(str(new)) == [("400", "FF", "11")]


def test_fold_applies_inside_a_wider_window(tmp_path):
    """A 2-byte repoint inside a 16-byte blob window lands inside that window."""
    sup = tmp_path / "labels.tsv"
    new = tmp_path / "repaint.tsv"
    win_old = "00" * 16
    win_new = "11223344556677889900aabbccddeeff"
    _write(sup, ["256\t%s\t%s" % (win_old, win_new)])
    _write(new, ["258\t3344\teeff"])
    gfx_supersede.supersede(str(sup), str(new))
    (off, old, merged), = _rows(str(sup))
    assert (off, old) == ("256", win_old)
    assert merged == (bytes.fromhex("1122") + b"\xee\xff"
                      + bytes.fromhex("556677889900aabbccddeeff")).hex()
    assert _rows(str(new)) == []


def test_broken_chain_exits_without_writing(tmp_path):
    sup = tmp_path / "labels.tsv"
    new = tmp_path / "repaint.tsv"
    _write(sup, ["256\tAA\tBB"])
    _write(new, ["256\tZZ\tEE"])
    with pytest.raises(SystemExit):
        gfx_supersede.supersede(str(sup), str(new))
    assert _rows(str(sup)) == [("256", "AA", "BB")]
    assert _rows(str(new)) == [("256", "ZZ", "EE")]