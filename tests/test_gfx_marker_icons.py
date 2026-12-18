"""The kifu marker-icon rows must stay in step with the painter, and the
encoded runs must survive the shared gbagfx chunky codec as an upright disc -
a nibble-order or tile-order slip renders four swapped quadrants on screen."""
import os

import _boot  # noqa: F401
import gbagfx
from gfx_marker_icons import BLACK_OFF, WHITE_OFF, RUN, PAL, encode, icon_pixels

TSV = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "patches", "gfx_marker_icons.tsv")


def _decode_grid(raw):
    """128 run bytes -> 16x16 palette indices via the shared codec, tiles
    re-assembled in the objmap-verified 2x2 row-major order."""
    grid = [[0] * 16 for _ in range(16)]
    for t, (ty, tx) in enumerate(((0, 0), (0, 8), (8, 0), (8, 8))):
        px = gbagfx.decode("chunky", raw[t * 32:(t + 1) * 32])
        for r in range(8):
            for c in range(8):
                grid[ty + r][tx + c] = px[r * 8 + c]
    return grid


def test_rows_match_the_painter():
    rows = [r.rstrip("\n").split("\t") for r in open(TSV, encoding="utf-8")
            if r.strip() and not r.startswith("#")]
    assert len(rows) == 2
    for (off, old, new), kind in zip(rows, ("black", "white")):
        assert int(off) == (BLACK_OFF if kind == "black" else WHITE_OFF), \
            "row %s offset drift" % kind
        assert len(old) == len(new) == RUN * 2, "row %s not an in-place swap" % kind
        assert bytes.fromhex(new) == encode(kind), "row %s is not the painter's art" % kind
        assert old != new, "row %s paints nothing" % kind


def test_runs_decode_to_upright_stones():
    for kind in ("black", "white"):
        grid = _decode_grid(encode(kind))
        assert grid == icon_pixels(kind), "%s stone does not round-trip" % kind
        for y, x in ((0, 0), (0, 15), (15, 0), (15, 15)):
            assert grid[y][x] == 0, "%s stone corner not transparent" % kind
        assert all(grid[8][x] != 0 for x in range(4, 12)), \
            "%s stone body row not filled" % kind
        assert grid[7][7] != 0 and grid[8][8] != 0, "%s stone centre empty" % kind


def test_black_is_darker_than_white():
    black = _decode_grid(encode("black"))
    white = _decode_grid(encode("white"))

    def lum(idx):
        v = PAL[idx]
        return (v >> 10 & 31) + (v >> 5 & 31) + (v & 31)

    body_b = black[8][8]
    body_w = white[8][8]
    assert body_b != body_w, "both stones share a body index"
    assert lum(body_b) < lum(body_w), "black stone is not darker than white"