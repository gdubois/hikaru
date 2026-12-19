"""The GAMES replay-button word run: the 12-tile encode must put each 8x8 canvas
cell at the tile the hardware reads for that screen cell, left pixel of a nibble
pair in the low nibble, and the REPLAY word must fit the 48x16 cell centred."""
import os

import _boot  # noqa: F401
from gfx_replay_label import (BG, INK, RUN, W, WORD_OFF, _cell_tile,
                              decode_run, encode_run, render_grid)

TSV = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "patches", "gfx_replay_label.tsv")


def _decode_tile(run, t):
    """One 32-byte tile -> 8x8 palette grid, left pixel = low nibble (test-side)."""
    grid = []
    for r in range(8):
        row = []
        for c in range(8):
            b = run[t * 32 + r * 4 + (c >> 1)]
            row.append((b >> ((c & 1) * 4)) & 0x0F)
        grid.append(row)
    return grid


def test_nibble_order_left_pixel_low():
    grid = [[BG] * W for _ in range(16)]
    grid[8][0] = INK  # one pixel, tile (8,0)'s first canvas cell
    run = encode_run(grid)
    t = _cell_tile(0, 1)
    assert (run[t * 32] & 0x0F) == INK, "left pixel landed in the high nibble"
    assert (run[t * 32] >> 4) == BG


def test_each_screen_cell_lands_in_its_tile():
    grid = render_grid()
    run = encode_run(grid)
    for cy in range(2):
        for cx in range(W // 8):
            want = [row[cx * 8:cx * 8 + 8] for row in grid[cy * 8:cy * 8 + 8]]
            got = _decode_tile(run, _cell_tile(cx, cy))
            assert got == want, "tile %d misplaced screen cell (%d,%d)" % (
                _cell_tile(cx, cy), cx, cy)


def test_word_fits_the_cell_centred():
    grid = render_grid()
    cols = [x for x in range(W) if any(grid[y][x] == INK for y in range(16))]
    rows = [y for y in range(16) if any(grid[y][x] == INK for x in range(W))]
    assert cols[0] == 6 and cols[-1] == 40, "REPLAY must be 35 px centred in 48"
    assert rows == list(range(4, 11)), "7 px caps must sit on rows 4-10"
    assert decode_run(encode_run(grid)) == grid


def test_shipped_row_matches_the_painter():
    with open(TSV, encoding="utf-8") as f:
        lines = [l for l in f.read().splitlines() if l and not l.startswith("#")]
    assert len(lines) == 1, "the stage is one whole-run row"
    off, old, new = lines[0].split("\t")
    assert int(off) == WORD_OFF == 5106508
    assert len(old) == len(new) == RUN * 2
    assert new == encode_run(render_grid()).hex(), "stage drifts from the painter"
    assert old != new, "a no-op row paints nothing on screen"