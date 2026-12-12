#!/usr/bin/env python3
"""Pass 137: is the options-screen BG1 tilemap blob-derived (ROM-patchable) or computed?

Decodes the BG1 tilemap (VRAM 0xE800, 32x32 u16 cells, tile index = cell & 0x3FF) from a
VRAM dump, then matches each populated row against the ROM. The verdict this establishes:

  - If every populated row's cells appear verbatim in a contiguous ROM region, the tilemap
    is a ROM-resident "blob" the game copies into VRAM at runtime (pass 137 traced the
    writer: a CPU row-copy loop, r8 = blob row pointer, +0x3C per row). A stage TSV / ROM
    byte edit can then re-point ANY cell -> a defect that is just a wrong tile index is
    patchable without a code hook.
  - If only a row's non-blank run matches while its blank cells are computed, a tile-0
    cell is NOT a blob cell and re-pointing it needs a hook.

Two match kinds per row:
  FULL     - the whole 32-cell row (blanks included) is a verbatim ROM run.
  RUN      - the longest non-blank cell run is a verbatim ROM run (blanks may be re-inserted).

usage: gfx_tilemap_blob.py ROM --vram VRAM_BIN [--map 0xE800] [--lo 0x33C000] [--hi 0x33E200]

ROM and the VRAM dump are arguments; no game table is baked in (the map offset, the search
window and the tile-index mask are CLI/env defaults, overridable). Pure matching logic is
exposed for tests; the file/VRAM reads live in main().
"""
import argparse
import struct

TILE_MASK = 0x3FF  # 4bpp charbase: tile index is the low 10 bits of a cell


def decode_cells(vram, map_off=0xE800, rows=32, cols=32):
    """VRAM bytes -> rows x cols list of u16 cells."""
    n = rows * cols
    return list(struct.unpack("<%dH" % n, vram[map_off:map_off + 2 * n]))


def find_all(seq, rom, lo, hi):
    """All offsets in rom[lo:hi] where seq occurs (overlapping-safe: advances by 1)."""
    out = []
    i = rom.find(seq, lo, hi)
    while i != -1:
        out.append(i)
        i = rom.find(seq, i + 1, hi)
    return out


def longest_run(row, mask=TILE_MASK):
    """(start_col, end_col) inclusive of the longest consecutive non-blank cell run.

    A cell is blank when its tile index (cell & mask) is 0. Returns (-1, -1) if the row
    has no non-blank cell.
    """
    best = (-1, -1)
    cur_start = None
    for c, v in enumerate(row):
        if v & mask:
            if cur_start is None:
                cur_start = c
        else:
            if cur_start is not None and (best[1] - best[0]) < (c - 1 - cur_start):
                best = (cur_start, c - 1)
            cur_start = None
    if cur_start is not None and (best[1] - best[0]) < (len(row) - 1 - cur_start):
        best = (cur_start, len(row) - 1)
    return best


def match_row(row, rom, lo, hi, mask=TILE_MASK, min_run=4):
    """Match one tilemap row to the ROM.

    Returns dict: full (list of offsets), run (list of offsets), run_cols (start,end),
    tiles (run tile indices). A row with no >=min_run non-blank run is skipped for RUN.
    """
    full = find_all(struct.pack("<%dH" % len(row), *row), rom, lo, hi)
    c0, c1 = longest_run(row, mask)
    run, tiles = [], []
    if c0 >= 0 and (c1 - c0 + 1) >= min_run:
        run = find_all(struct.pack("<%dH" % (c1 - c0 + 1), *row[c0:c1 + 1]), rom, lo, hi)
        tiles = [v & mask for v in row[c0:c1 + 1]]
    return {"full": full, "run": run, "run_cols": (c0, c1), "tiles": tiles}


def match_all(cells, rom, lo, hi, rows=32, cols=32, mask=TILE_MASK):
    """match_row for every populated row; returns list of (row_index, result)."""
    out = []
    for r in range(rows):
        row = cells[r * cols:(r + 1) * cols]
        if all(v & mask == 0 for v in row):
            continue
        out.append((r, match_row(row, rom, lo, hi, mask)))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("rom")
    ap.add_argument("--vram", required=True, help="VRAM dump (>= map+0x800 bytes)")
    ap.add_argument("--map", default="0xE800", help="tilemap offset in VRAM (default 0xE800)")
    ap.add_argument("--lo", default="0x33C000", help="ROM search window start")
    ap.add_argument("--hi", default="0x33E200", help="ROM search window end")
    a = ap.parse_args()
    rom = open(a.rom, "rb").read()
    vram = open(a.vram, "rb").read()
    lo, hi, map_off = int(a.lo, 0), int(a.hi, 0), int(a.map, 0)
    cells = decode_cells(vram, map_off)
    print("=== BG1 tilemap @0x%X: per-row ROM match in 0x%X-0x%X ===" % (map_off, lo, hi))
    matched = 0
    for r, m in match_all(cells, rom, lo, hi):
        c0, c1 = m["run_cols"]
        tags = []
        if m["full"]:
            tags.append("FULL@%s" % [hex(h) for h in m["full"]])
        if m["run"]:
            tags.append("RUN[%d-%d]@%s" % (c0, c1, [hex(h) for h in m["run"]]))
        print("r%02d n=%2d  %s" % (r, len(m["tiles"]), "  ".join(tags) if tags else "NO MATCH"))
        if m["full"] or m["run"]:
            matched += 1
    print("%d populated row(s) matched a verbatim ROM run" % matched)


if __name__ == "__main__":
    main()