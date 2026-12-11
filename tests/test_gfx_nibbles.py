"""gfx_nibbles: the 8x8 4bpp chunky layout the stage rows are encoded in.

Pinned from row 3943716 (options-plate ERASE-A apex cell): its hex puts the
on-screen apex fragment (index 1) at cols 6-7, rows 5-7, and the plate stripe
at cols 2-3 rows 0-4; the 2bpp plane-major model that shipped before pass 131
read the same bytes as noise. Low nibble = left pixel, the house convention
(atlas_codec, gfx_barwords, gfx_bandtext).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "tools"))
import gfx_nibbles  # noqa: E402

RESTORED = ("00cd000000cd000000cd000000c0000000c00000000000110100001111000011")
TSV = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "..", "patches", "gfx_labels.tsv")


def test_layout_facts():
    g = gfx_nibbles.decode(RESTORED)
    for r in (5, 6, 7):
        assert (g[r][6], g[r][7]) == (1, 1), r  # apex fragment, x86-87
    assert (g[0][2], g[0][3]) == (13, 12)  # plate stripe, low nibble = left


def test_roundtrip():
    assert gfx_nibbles.encode(gfx_nibbles.decode(RESTORED)) == RESTORED


def test_set_patch_hits_one_nibble():
    g = gfx_nibbles.decode(RESTORED)
    g[5][6] = 0  # low nibble of byte 23 only
    enc = gfx_nibbles.encode(g)
    assert enc[44:48] == "0010"
    assert enc[:44] == RESTORED[:44]


def _shipped_row(off):
    for line in open(TSV, encoding="utf-8"):
        f = line.rstrip("\n").split("\t")
        if f[0].startswith("#") or len(f) < 3:
            continue
        if int(f[0], 0) == off:
            return f[2]
    raise AssertionError("row %s missing from gfx_labels.tsv" % off)


def test_shipped_row_decodes():
    g = gfx_nibbles.decode(_shipped_row(3942404))
    assert tuple(g[1][0:6]) == (1, 1, 1, 1, 1, 1)  # RENAME E arm
    assert tuple(g[7][0:4]) == (1, 1, 1, 1)
    assert g[1][6] == 0