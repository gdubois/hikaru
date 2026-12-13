#!/usr/bin/env python3
"""gfx_options_p145.py - options-plate geometry pass (pass 145).

Three user-directed changes to the options plate, all tile-byte repaints (no
tilemap repoint):

1. ERASE DATA rides 4 px high: the word window starts at y49 while the row
   pitch is 36 (RENAME glyph 0 at y17, END at y89), so the middle row needs
   y53. The word is re-split across three tile rows: glyph rows 0-2 in the
   top tile rows 5-7, glyph rows 3-10 in the bottom tile rows 0-7, glyph rows
   11-12 in the bar tile rows 0-1 (which pass 142 had cleared).
2. The word-width dither band under each sentence (bottom tile rows 6-7 on
   RENAME and END) is removed.
3. The ERASE bar stack carries 3 dither rows where the other two rows carry
   one: rows 2-3 are cleared so the kept 1 px cyan line (bar tile row 4, the
   dither row directly above the blue row 5) matches RENAME/END.

Tick decoration (palette >= 11 cells in the top tiles' rows 0-4) stays put:
it sits above the word and keeps its relation to it after the shift.
"""
import argparse

from gfx_options_p142 import FONT, encode, grid, render  # noqa: F401

CHARBASE = 0xC000
MAPBASE = 0xE800
CBASE = 0x3C1E44  # verified linear charbase ROM map (pass 142)
ROW6_B = 3397684  # ROM tilemap blob for map row 6 (pass 142)
ROW_BYTES = 60    # bytes between consecutive map-row blobs (pass 142)

WORD, WX = "ERASE DATA", 65
WY = 53           # 36 px pitch: RENAME glyph 0 at y17, END at y89
TOP_Y, BOT_Y, BAR_Y = 48, 56, 64  # top/bottom/bar tile row origins
TICK_MIN = 11     # tick palette starts here (ink 1, dither 10, bar 8/9)


def map_idx(vram, row, col):
    ent = vram[MAPBASE + row * 64 + col * 2:MAPBASE + row * 64 + col * 2 + 2]
    return int.from_bytes(ent, "little") & 0x3FF


def vram_tile(vram, idx):
    return vram[CHARBASE + idx * 32:CHARBASE + idx * 32 + 32]


def tick_cells(g):
    """Tick decoration cells (palette >= 11) in rows 0-4, as (row, col)."""
    return [(r, c) for r in range(5) for c in range(8) if g[r][c] >= TICK_MIN]


def window(bm, col, y0):
    """8x8 ink grid for tile column `col` painting bitmap window at y0."""
    out = []
    for r in range(8):
        y = y0 + r
        out.append([1 if bm.get(8 * col + c, {}).get(y, 0) else 0
                    for c in range(8)])
    return out


def paint(rom, vram, word=WORD):
    """Stage rows (off, old_hex, new_hex) for the pass-145 geometry."""
    bm = render(word, WX, WY)
    rows, warn = [], []

    def emit(idx, g):
        off = CBASE + idx * 32
        new = encode(g)
        old = rom[off:off + 32]
        if bytes(old) != new:
            if bytes(vram_tile(vram, idx)) != old:
                warn.append(idx)  # VRAM slot diverges from linear slot
            rows.append((off, bytes(old).hex(), new.hex()))

    # ---- ERASE DATA word, re-split for the y53 window ----
    for col in range(8, 20):
        top = grid(vram_tile(vram, map_idx(vram, 6, col)))
        g = [[0] * 8 for _ in range(8)]
        for r, c in tick_cells(top):  # tick keeps its place above the word
            g[r][c] = top[r][c]
        win = window(bm, col, TOP_Y)
        for r in range(5, 8):  # glyph rows 0-2; rows 0-4 keep tick only
            g[r] = win[r]
        emit(map_idx(vram, 6, col), g)

        g = [[0] * 8 for _ in range(8)]
        win = window(bm, col, BOT_Y)
        for r in range(8):  # glyph rows 3-10; the band rows die with the split
            g[r] = win[r]
        emit(map_idx(vram, 7, col), g)

    for col in range(7, 26):
        idx = map_idx(vram, 8, col)
        old = grid(vram_tile(vram, idx))
        g = [row[:] for row in old]
        win = window(bm, col, BAR_Y)
        for r in range(2):  # glyph rows 11-12 land in the cleared rows
            g[r] = win[r]
        g[2] = [0] * 8      # bar stack trims 3 dither rows to the 1 px line
        g[3] = [0] * 8
        emit(idx, g)        # rows 4-7 kept: cyan line, blue, dark, tick

    # ---- word-width dither band under RENAME and END ----
    for row in (3, 12):
        for col in range(8, 17):
            idx = map_idx(vram, row, col)
            old = grid(vram_tile(vram, idx))
            if not any(old[6]) and not any(old[7]):
                continue
            g = [row[:] for row in old]
            g[6] = [0] * 8
            g[7] = [0] * 8
            emit(idx, g)

    seen, out = set(), []
    for off, o, n in sorted(rows):
        if (off, o, n) in seen:
            continue
        seen.add((off, o, n))
        out.append((off, o, n))
    return out, warn


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("rom", help="post-text build image the old bytes are read from")
    ap.add_argument("--vram", required=True, help="live VRAM dump at the options frame")
    ap.add_argument("--tsv", default="patches/gfx_options_p145.tsv")
    a = ap.parse_args()
    rom = open(a.rom, "rb").read()
    vram = open(a.vram, "rb").read()
    rows, warn = paint(rom, vram)
    with open(a.tsv, "w", encoding="utf-8", newline="\n") as f:
        for off, o, n in rows:
            f.write(f"{off}\t{o}\t{n}\n")
    print("rows:", len(rows), "warn:", [hex(i) for i in warn])


if __name__ == "__main__":
    main()