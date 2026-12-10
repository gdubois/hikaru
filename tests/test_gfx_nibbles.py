"""gfx_nibbles: the 16x8 plane-major layout the stage rows are actually encoded in.

Pinned from row 3942404 (the RENAME E-arm row, pass 129): its hex puts ink
(index 1) at row 2 cols 3/7/11/15 and plate dither (index 2) at row 6 cols
3/7/11/15; the tick nibble cleared in pass 129 is plane1 row 7 col 7 (byte 30
bit 0), which must read back as 0.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "tools"))
import gfx_nibbles  # noqa: E402

RESTORED = ("0000000011111100000000000000000000000000000000000000000011110000")
TSV = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "..", "patches", "gfx_labels.tsv")


def test_layout_facts():
    g = gfx_nibbles.decode(RESTORED)
    assert (g[2][3], g[2][7], g[2][11], g[2][15]) == (1, 1, 1, 1)
    assert (g[6][3], g[6][7]) == (2, 2)
    assert g[7][7] == 0  # the tick nibble pass 129 cleared


def test_roundtrip():
    assert gfx_nibbles.encode(gfx_nibbles.decode(RESTORED)) == RESTORED


def test_set_patch_sets_both_planes():
    g = gfx_nibbles.decode(RESTORED)
    g[7][7] = 3  # ink + dither plane bit: byte 14 and byte 30 bit 0
    assert gfx_nibbles.encode(g).endswith("11110100")

def _shipped_row():
    for line in open(TSV, encoding="utf-8"):
        f = line.rstrip("\n").split("\t")
        if f[0].startswith("#") or len(f) < 3:
            continue
        if int(f[0], 0) == 3942404:
            return f[2]
    raise AssertionError("row 3942404 missing from gfx_labels.tsv")


def test_shipped_row_decodes():
    g = gfx_nibbles.decode(_shipped_row())
    assert (g[2][3], g[2][7]) == (1, 1)
    assert g[7][7] == 0