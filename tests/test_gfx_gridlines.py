"""Pass 108 grid-stray fix (patches/gfx_gridlines.tsv): the interpolator lands a line
stray on the line ramp, a face 52 becomes the tile majority face, and the shipped stage
keeps the 3-column tile-row contract (see docs/text-index.tsv gfx.gridlines.stray)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from gfx_gridlines import _interp, stray_rows, MAP_VRAM

HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = os.path.join(HERE, "..", "patches", "gfx_gridlines.tsv")


def test_interp_lands_on_the_ramp():
    assert _interp([60, 49, 64], {1})[1] == 62
    assert _interp([60, 61, 49], {2})[2] == 61   # edge: nearest clean side

def _synthetic():
    base = 0x1000
    rom = bytearray(base + 64 * 64)
    rom[base:base + 64] = bytes([200] * 64)
    rom[base + 64:base + 128] = bytes(60 + r for r in range(8)) * 8
    rom[base + 64 + 3 * 8 + 3] = 49          # line stray at screen (11,3)
    rom[base + 2 * 8 + 5] = 52               # face stray at screen (5,2)
    vram = bytearray(MAP_VRAM + 64 * 30)
    for by in range(20):
        for bx in range(30):
            o = MAP_VRAM + by * 64 + bx * 2
            vram[o] = 33 if bx == 1 else 32
            vram[o + 1] = 0
    return rom, vram, base

def test_stray_rows_fix_both_classes():
    rom, vram, base = _synthetic()
    rows = {int(r.split("\t")[0]): r.split("\t") for r in stray_rows(rom, vram, base)}
    assert set(rows) == {base, base + 64}
    new = bytes.fromhex(rows[base + 64][2])
    assert new[3 * 8 + 3] == 63              # 49 -> interp of the clean column ramp (62,64)
    assert 49 not in new and 52 not in new
    new0 = bytes.fromhex(rows[base][2])
    assert new0[2 * 8 + 5] == 200            # 52 on the face -> majority face byte
    assert new0[3 * 8 + 3] == rom[base + 3 * 8 + 3]   # untouched pixels stay


def test_shipped_stage_keeps_the_tile_row_contract():
    for n, row in enumerate(open(TABLE, encoding="utf-8"), 1):
        off, old, new = row.rstrip("\n").split("\t")
        assert len(old) == len(new) == 128, n
        int(off, 10)
        bytes.fromhex(old)
        bytes.fromhex(new)


def test_shipped_stage_stays_off_the_board_sheet():
 # Pass 109: the match-setup/komi/hcap board preview reads tiles at/above the plate
 # sheet end as 4bpp line ink; rewriting the 49/52 there turns line segments white.
 # Only the row-0 tiles below 0x5EC080 ship; regenerating the full 144-row set
 # would regress the board.
 for n, row in enumerate(open(TABLE, encoding="utf-8"), 1):
     off = int(row.split("\t")[0])
     assert off < 0x5EC080, n