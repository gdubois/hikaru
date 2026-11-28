"""Name-entry plate drop + confirm-cell lettering (patches/gfx_platedrop.tsv): table
shape, every byte it touches stays inside the tile windows the f4600 zeroing sweep
mapped, and the confirm cell ends up reading OK (see docs/text-index.tsv
gfx.namebuttons)."""
import pytest
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from gfx_platedrop import LABELS, CHROME, CONFIRM

HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = os.path.join(HERE, "..", "patches", "gfx_platedrop.tsv")
JP_ROM = os.path.join(HERE, "..", "rom", "Hikaru no Go (Japan).gba")


def plate_tile_bytes():
    cov = set()
    for base in LABELS + CHROME + CONFIRM:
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


def test_runs_stay_in_the_mapped_tiles():
    cov = plate_tile_bytes()
    assert len(cov) // 32 >= 40, "tile window list lost tiles"
    for row in open(TABLE, encoding="utf-8").read().splitlines():
        if row.startswith("#") or not row.strip():
            continue
        off, _, new = row.split("\t")
        off, n = int(off), len(bytes.fromhex(new))
        assert all(off + i in cov for i in range(n)), "run %d leaves the mapped tiles" % off


def confirm_canvas():
    """Decode the 8 confirm-cell tiles after the table is applied to the base dump:
    a (32 x 16) grid of palette indices, screen x208-240 / y144-160."""
    if not os.path.exists(JP_ROM):
        pytest.skip("rom/ not present (gitignored input; see README)")
    rom = bytearray(open(JP_ROM, "rb").read())
    for row in open(TABLE, encoding="utf-8").read().splitlines():
        if row.startswith("#") or not row.strip():
            continue
        off, old, new = row.split("\t")
        off, old, new = int(off), bytes.fromhex(old), bytes.fromhex(new)
        assert rom[off:off + len(old)] == old, "table does not apply to the base dump"
        rom[off:off + len(new)] = new
    grid = [[0] * 32 for _ in range(16)]
    for j, o in enumerate(CONFIRM):
        for p in range(64):
            grid[(j // 4) * 8 + p // 8][(j % 4) * 8 + p % 8] = (rom[o + p // 2] >> (4 * (p & 1))) & 0xF
    return grid


def test_confirm_cell_reads_ok():
    """The ruling-36 art slice is only done when the cell carries English ink: a
    mis-painted label (wrong tile order, wrong nibble order, blank paint) would
    otherwise still read as an empty plate."""
    grid = confirm_canvas()
    ink = [(x, y) for y, row in enumerate(grid) for x, v in enumerate(row) if v == 15]
    assert len(ink) == 120, "expected the 5x7 'OK' at 2x (30 px * 4)"
    assert all(v in (0, 15) for row in grid for v in row), "JP glyph ink survives"
    xs = [x for x, _ in ink]
    ys = [y for _, y in ink]
    assert (min(xs), min(ys), max(xs), max(ys)) == (5, 1, 26, 14), "label off-centre"
