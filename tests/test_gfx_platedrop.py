"""Name-entry plate drop (patches/gfx_platedrop.tsv): table shape, and every byte
it touches must stay inside the tile windows the f4600 zeroing sweep mapped, as
listed by tools/gfx_platedrop.py (see docs/text-index.tsv gfx.namebuttons)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from gfx_platedrop import LABELS, CHROME

HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = os.path.join(HERE, "..", "patches", "gfx_platedrop.tsv")


def plate_tile_bytes():
    cov = set()
    for base in LABELS + CHROME:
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
