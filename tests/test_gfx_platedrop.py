"""Name-entry plate drop + confirm-cell lettering (patches/gfx_platedrop.tsv): table
shape, every byte it touches stays inside the tile windows the f4600 zeroing sweep
mapped, and the confirm cell ends up reading OK (see docs/text-index.tsv
gfx.namebuttons)."""
import pytest
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from gfx_platedrop import LABELS, CONFIRM

HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = os.path.join(HERE, "..", "patches", "gfx_platedrop.tsv")
JP_ROM = os.path.join(HERE, "..", "rom", "Hikaru no Go (Japan).gba")


def plate_tile_bytes():
    cov = set()
    for base in LABELS + CONFIRM:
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


def test_windows_sit_on_the_record_grid():
    """Pass 71's windows ran `0x14` off the HG-04 payload grid, so every window cut
    two tiles in half and the shipped button row kept a light streak plus stray
    dashes (docs/re/name-entry.md §Ruling 36 art)."""
    for o in LABELS + CONFIRM:
        assert o % 0x20 == 0x3E9054 % 0x20, "window %x is off the payload grid" % o


def test_runs_stay_in_the_mapped_tiles():
    cov = plate_tile_bytes()
    assert len(cov) // 32 == len(LABELS) + len(CONFIRM), "tile windows overlap"
    for row in open(TABLE, encoding="utf-8").read().splitlines():
        if row.startswith("#") or not row.strip():
            continue
        off, _, new = row.split("\t")
        off, n = int(off), len(bytes.fromhex(new))
        assert all(off + i in cov for i in range(n)), "run %d leaves the mapped tiles" % off


def test_dead_cells_end_up_blank():
    """Applying the shipped table to the base dump must leave every label tile a
    single flat index - an off-grid window would leave JP glyph ink behind."""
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
    for o in LABELS:
        face = rom[o] & 0xF
        assert rom[o:o + 32] == bytes([face | face << 4]) * 32, "tile %x not blanked" % o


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
    for row in open(OKTABLE, encoding="utf-8"):
        if row.startswith("#") or not row.strip():
            continue
        off, old, new = row.rstrip("\n").split("\t")
        off, old, new = int(off), bytes.fromhex(old), bytes.fromhex(new)
        assert rom[off:off + len(old)] == old, "okcenter does not apply after platedrop"
        rom[off:off + len(new)] = new
    grid = [[0] * 32 for _ in range(16)]
    for j, o in enumerate(CONFIRM):
        for p in range(64):
            grid[(j // 4) * 8 + p // 8][(j % 4) * 8 + p % 8] = (rom[o + p // 2] >> (4 * (p & 1))) & 0xF
    return grid


OKTABLE = os.path.join(HERE, "..", "patches", "gfx_okcenter.tsv")
CHROME_CELLS = [(0x3E26E4, 208, 128), (0x3E2724, 216, 128), (0x3E2764, 224, 128),
                (0x3E2EE4, 208, 136), (0x3E2F24, 216, 136), (0x3E2F64, 224, 136),
                (0x3DF824, 208, 144), (0x3DF7E4, 216, 144), (0x3DF024, 224, 144)]


def test_confirm_cell_is_blank_and_label_lives_on_the_chrome_face():
    """Pass 89 moved the OK label off the 0x3E9044 record (its 8 confirm tiles
    blanked, the old bottom-hung ink overhanging the border) onto the 8bpp chrome
    face: the tiles must end up empty and every chrome cell must carry white ink."""
    grid = confirm_canvas()
    assert all(v == 0 for row in grid for v in row), "old label ink survives"
    rows, olds = {}, {}
    for row in open(OKTABLE, encoding="utf-8"):
        if row.startswith("#") or not row.strip():
            continue
        off, ohex, nhex = row.rstrip("\n").split("\t")
        olds[int(off)] = bytes.fromhex(ohex)
        rows[int(off)] = bytes.fromhex(nhex)
    ink = [(x + i % 8, y + i // 8) for o, x, y in CHROME_CELLS
           for i, (a, b) in enumerate(zip(rows[o], olds[o])) if a == 0xFF and b != 0xFF]
    assert ink, "no OK ink on the chrome face"
    xs, ys = [p[0] for p in ink], [p[1] for p in ink]
    assert (min(xs), min(ys), max(xs), max(ys)) == (212, 133, 227, 145), \
        "label not centred in the button face (y125-156)"
