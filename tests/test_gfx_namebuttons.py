"""Name-entry mode buttons (patches/gfx_namebuttons.tsv): table shape, and every
byte it touches must stay inside the button-art tiles mapped by the committed
sweep log tools/labelpaint_tiles.txt (see tools/gfx_labelpaint.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from gfx_labelpaint import load_tiles

HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = os.path.join(HERE, "..", "patches", "gfx_namebuttons.tsv")
TILES = os.path.join(HERE, "..", "tools", "labelpaint_tiles.txt")
X0, X1, Y0, Y1 = 112, 239, 144, 155  # the four button cells on screen


def button_tile_bytes():
    """ROM bytes belonging to tiles that draw inside the button row."""
    cov = set()
    for base, cells in load_tiles(TILES).items():
        if any(X0 <= x <= X1 and Y0 <= y <= Y1 for x, y in cells):
            cov.update(range(base, base + 32))
    return cov


def test_table_shape():
    rows = [l.split("\t") for l in open(TABLE, encoding="utf-8").read().splitlines()
            if l.strip() and not l.startswith("#")]
    assert len(rows) >= 30
    seen = set()
    for off, old, new in rows:
        off = int(off)
        assert off not in seen, "overlapping/dupe offset"
        seen.add(off)
        assert len(bytes.fromhex(old)) == len(bytes.fromhex(new)), "run length changed"


def test_runs_stay_in_the_button_art():
    cov = button_tile_bytes()
    assert len(cov) // 32 >= 20, "button tile map lost tiles"
    for row in open(TABLE, encoding="utf-8").read().splitlines():
        if row.startswith("#") or not row.strip():
            continue
        off, _, new = row.split("\t")
        off, n = int(off), len(bytes.fromhex(new))
        assert all(off + i in cov for i in range(n)), "run %d leaves the button art" % off
