"""Drawn-label stage: the tile codec must keep tile order, and the shipped
table in patches/gfx_labels.tsv must stay internally consistent."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from gfx_labels import block_get, block_put, blit

TABLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "patches", "gfx_labels.tsv")


def test_block_codec_round_trips():
    rom = bytes(range(256))
    for fmt in ("chunky", "gba"):
        assert block_put(block_get(rom, 0, 32, 16, fmt), 32, 16, fmt) == rom


def test_drawn_ink_lands_in_the_right_tile():
    # x=25 of a 32x16 block sits in tile column 3 (tile-local x 1..); before the
    # fix the blit was row-major while blocks were read/written tile-major,
    # which scattered every glyph across the block.
    img = block_get(bytes(256), 0, 32, 16, "chunky")
    blit(img, 32, 16, 25, 0, "I", 1, 7)
    blk = block_put(img, 32, 16, "chunky")
    assert blk[: 3 * 32] == bytes(3 * 32), "ink leaked into tiles left of the glyph"
    assert blk[4 * 32:] == bytes(len(blk) - 4 * 32), "ink leaked into the row below"
    tile = blk[3 * 32:4 * 32]
    ink = [(x, y) for y in range(8) for x in range(8)
           if (tile[4 * y + x // 2] >> (4 * (x & 1))) & 0xF]
    assert len(ink) >= 4, "glyph not drawn"
    assert all(x >= 1 for x, _ in ink), "ink left the glyph column"


def test_table_shape():
    rows = [l.split("\t") for l in open(TABLE, encoding="utf-8").read().splitlines()
            if l.strip() and not l.startswith("#")]
    assert len(rows) >= 6
    offs = set()
    for off, old, new in rows:
        off = int(off)
        assert off not in offs, "overlapping/dupe offset"
        offs.add(off)
        n = bytes.fromhex(new)
        assert len(bytes.fromhex(old)) == len(n) and len(n) % 32 == 0
