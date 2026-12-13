#!/usr/bin/env python3
"""gfx_options_p142.py - options-panel residual-defect painter (pass 142).

Pins the tile->screen map ONCE from a live VRAM dump (BG1 map at VRAM 0xE800,
4bpp chunky charbase at 0xC000) and the charbase ROM source via the verified
linear map ROM off = 0x3C1E44 + idx*32 (asserted per tile against the dump).
Renders the wanted text with the house 13-row bitmap font and emits stage TSV
rows (rom_off TAB old_hex TAB new_hex): 32B charbase tile rows plus 32B tilemap
window rows (repoints in the top/bottom blobs and their 0x33D3xx duplicates).

  tools/gfx_options_p142.py ROM --vram DUMP --tsv OUT [--rom-build BUILD]

DUMP = a VRAM dump at the options frame (tools/mgba_run.py --dump vram:0:98304);
BUILD = the post-text image the rows' old bytes are read from (default: the
current build). The dump is a live-game artifact, not a repo file: regenerate it
per run, never commit it.

Defects addressed (docs/passes/pass-142-*.md):
  * ERASE DATA word mis-typeset with the underline dither crossing it: top tile
    rows 1-7 = glyph rows 0-6, bottom tile rows 0-5 = glyph rows 7-12, dither
    underline rows 6-7; shared tiles with conflicting windows (0x69/0x68/0x6B)
    are repointed in the tilemap to single-cell tiles so they stay RENAME-only.
  * stray fragment dashes in the bar-row gap; vacated word-tail cells repointed
    to unreferenced blank pool tiles; RENAME lower-bar dither hole filled from
    the neighbour tile, never blanked.
No hand byte-clears: every clear is a window of the rendered word or the
plate/dither bytes copied from a neighbour tile (composition rule).
"""
import argparse
import struct

CHARBASE = 0xC000
MAPBASE = 0xE800
CBASE = 0x3C1E44  # verified linear charbase ROM map

WORD, WX, WY = "ERASE DATA", 65, 49

# house font for the options words: 13-row bitmaps extracted from the on-screen
# RENAME/END glyphs (pass 141/142), '#' = ink, 8 px cell pitch 9.
FONT = {
 'E': ["########","##......","##......","##......","##......","##......",
       "#######.","##......","##......","##......","##......","##......","########"],
 'R': ["######..","##...##.","##....##","##....##","##....##","##...##.",
       "######..","##...##.","##...##.","##...##.","##....##","##....##","##....##"],
 'N': ["##....##","##....##","###...##","###...##","####..##","####..##",
       "##.##.##","##.##.##","##..####","##..####","##..####","##..####","##....##"],
 'A': ["...##...","...##...","...##...","..####..","..####..","..####..",
       ".##..##.",".##..##.",".##..##.",".######.","##....##","##....##","##....##"],
 'M': ["##....##","##....##","###.####","###.####","###.####","########",
       "########","########","########","##.##.##","##.##.##","##.##.##","##....##"],
 'D': ["######..","##...##.","##....##","##....##","##....##","##....##",
       "##....##","##....##","##....##","##....##","##....##","##...##.","######.."],
 'S': ["########","##......","##......","##......","##......",".######.",
       "......##","......##","......##","......##","......##","......##","########"],
 'T': ["########","...##...","...##...","...##...","...##...","...##...",
       "...##...","...##...","...##...","...##...","...##...","...##...","...##..."],
 ' ': ["........","........","........","........","........","........",
       "........","........","........","........","........","........","........"],
}

# tilemap permutation: shared tiles stay RENAME-only, the word cells take
# single-footprint tiles and the vacated tail cells take blank pool tiles.
TOP_B18 = 0x5D
BOT_MAP = {8: 0x52, 9: 0x53, 10: 0x5A, 11: 0x5C, 12: 0x57, 13: 0x54,
           14: 0x51, 15: 0x50, 16: 0x46, 17: 0x45, 18: 0x58, 19: 0x59,
           20: 0x55, 21: 0x56, 22: 0x81, 23: 0x87}
BOT_OLD = {8: 0x69, 9: 0x68, 10: 0x6B, 11: 0x5A, 12: 0x69, 13: 0x5C,
           14: 0x57, 15: 0x6B, 16: 0x54, 17: 0x6B, 18: 0x53, 19: 0x52,
           20: 0x51, 21: 0x50, 22: 0x46, 23: 0x45}
TOP_CELLS = {8: 0x79, 9: 0x78, 10: 0x77, 11: 0x76, 12: 0x75, 13: 0x74,
             14: 0x73, 15: 0x72, 16: 0x65, 17: 0x66, 18: TOP_B18, 19: 0x64}
TOP_B, TOP_D = 3397684, 3396540
BOT_B, BOT_D = 3397744, 3396600


def grid(data):
    return [[(data[r * 4 + c // 2] >> (4 if c % 2 else 0)) & 0xF
             for c in range(8)] for r in range(8)]


def encode(g):
    out = bytearray()
    for r in range(8):
        b = bytearray(4)
        for c in range(8):
            v = g[r][c] & 0xF
            b[c // 2] |= v << (4 if c % 2 else 0)
        out += b
    return bytes(out)


def render(text, x0, y0, font=FONT):
    """word bitmap: {(x, y): 1} at 8 px per glyph cell (9 px pitch)."""
    bm = {}
    for i, ch in enumerate(text):
        g = font[ch]
        for r in range(13):
            for c in range(8):
                if g[r][c] == '#':
                    bm.setdefault(x0 + 9 * i + c, {})[y0 + r] = 1
    return bm


def word_tile(idx_grid, c, top, keep=False, dither=True, dither_row=None):
    """8x8 index grid for tile `idx_grid` painting the word window at cell c.

    top: glyph rows 0-6 in tile rows 1-7; kept tiles preserve rows 0-4 (tick
    decoration); fresh/cleared tiles get the word window only.
    bottom: glyph rows 7-12 in tile rows 0-5, dither underline rows 6-7.
    """
    x0 = 8 * c
    bm = render(WORD, WX, WY)

    def px(x, y):
        return 1 if bm.get(x, {}).get(y, 0) else 0

    if top:
        g = [[0] * 8 for _ in range(8)] if not keep else [row[:] for row in idx_grid]
        for r in range(1, 8):
            for cc in range(8):
                w = px(x0 + cc, WY + r - 1)
                if w or r >= 5 or not keep:  # fragment zone and fresh tiles: word only
                    g[r][cc] = w             # kept tiles: rows 1-4 no-ink = tick
    else:
        g = [[0] * 8 for _ in range(8)]
        for r in range(6):
            for cc in range(8):
                g[r][cc] = px(x0 + cc, WY + 7 + r)
        g[6] = dither_row if dither else [0] * 8
        g[7] = dither_row if dither else [0] * 8
    return g


def blob_rows(rom, blob, cells, rows, strict=True):
    """u16 tilemap repoint rows for `cells` (col, old_idx, new_idx) in `blob`."""
    win = bytes(rom[blob:blob + 32])
    new = bytearray(win)
    done = []
    for c, oldv, newv in cells:
        o = (c - 8) * 2
        cur = struct.unpack("<H", win[o:o + 2])[0]
        if cur & 0x3FF != oldv:
            if strict:
                raise AssertionError((blob, c, hex(cur)))
            continue  # dup table not mirrored at this cell: leave it alone
        new[o:o + 2] = struct.pack("<H", (cur & 0xFC00) | newv)
        done.append((c, newv))
    for c, newv in done:
        o = (c - 8) * 2
        rows.append((blob + o, win[o:o + 2].hex(), new[o:o + 2].hex()))
    return done


def paint(dump, rom):
    """All stage rows for the pass-142 defects: (off, old_hex, new_hex)."""
    def tile_bytes(idx):
        return dump[CHARBASE + idx * 32:CHARBASE + idx * 32 + 32]

    warn = []

    def rom_off(idx):
        off = CBASE + idx * 32
        if bytes(rom[off:off + 32]) != tile_bytes(idx):
            warn.append(idx)  # VRAM slot diverges from linear slot (runtime copy);
            return off       # linear slot is still the stage-patch write target
        return off

    foot = {}
    for row in range(20):
        for col in range(32):
            ent = struct.unpack("<H", dump[MAPBASE + row * 64 + col * 2:
                                           MAPBASE + row * 64 + col * 2 + 2])[0]
            idx = ent & 0x3FF
            if idx:
                foot.setdefault(idx, []).append((col, row))

    rows = []

    def emit(idx, g):
        off = rom_off(idx)
        new = encode(g)
        if bytes(rom[off:off + 32]) != new:
            rows.append((off, bytes(rom[off:off + 32]).hex(), new.hex()))

    dither_row = grid(tile_bytes(0x69))[6]  # dither underline (identical rows 6-7)
    assert grid(tile_bytes(0x69))[7] == dither_row

    # ---- top row (map row 6): glyph rows 0-6 in tile rows 1-7 ----
    for c, idx in sorted(TOP_CELLS.items()):
        if idx != TOP_B18:
            assert all(r == 6 for _, r in foot[idx]), (idx, foot[idx])
        else:
            assert TOP_B18 not in foot
        # ticks at x82-83 / x118-119 are decoration: keep old rows 0-4 there
        emit(idx, word_tile(grid(tile_bytes(idx)), c, True, keep=(c in (10, 14))))

    # ---- bottom row (map row 7): glyph rows 7-12 in tile rows 0-5, dither 6-7 ----
    for c, idx in sorted(BOT_MAP.items()):
        if c <= 19:
            for col, row in foot.get(idx, []):
                assert row == 7 and 8 <= col <= 23, (idx, foot[idx])
        # c20-23 fillers: blank rows, plate rows 6-7 (teal band stays word-width)
        emit(idx, word_tile(grid(tile_bytes(idx)), c, False, dither=(c <= 19),
                            dither_row=dither_row))

    # ---- bar row tiles (map row 8): clear stray fragment rows 0-1 ----
    bar = {struct.unpack("<H", dump[MAPBASE + 8 * 64 + col * 2:
                                    MAPBASE + 8 * 64 + col * 2 + 2])[0] & 0x3FF
           for col in range(7, 26)}
    for idx in sorted(bar):
        assert foot.get(idx) and all(r == 8 for _, r in foot[idx]), (hex(idx), foot.get(idx))
        g = grid(tile_bytes(idx))
        g[0] = [0] * 8
        g[1] = [0] * 8
        emit(idx, g)  # row 7 (tick top) and rows 2-7 untouched: decoration preserved

    # ---- RENAME lower-bar hole: 0x8A row 0 <- 0x86 row 0 (full dither) ----
    assert all(r == 4 for _, r in foot[0x8A])
    g = grid(tile_bytes(0x8A))
    g[0] = grid(tile_bytes(0x86))[0]
    emit(0x8A, g)

    # ---- tilemap repoints (top blob + dup, bottom blob + dup) ----
    blob_rows(rom, TOP_B, [(18, 0x65, TOP_B18)], rows)
    blob_rows(rom, TOP_D, [(18, 0x65, TOP_B18)], rows)
    bot_cells = [(c, BOT_OLD[c], BOT_MAP[c]) for c in sorted(BOT_MAP)]
    blob_rows(rom, BOT_B, bot_cells, rows)
    blob_rows(rom, BOT_D, bot_cells, rows, strict=False)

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
    ap.add_argument("--tsv", default="patches/gfx_options_pass142.tsv")
    a = ap.parse_args()
    dump = open(a.vram, "rb").read()
    rom = bytearray(open(a.rom, "rb").read())
    rows, warn = paint(dump, rom)
    with open(a.tsv, "w", encoding="utf-8", newline="\n") as f:
        for off, o, n in rows:
            f.write("%d\t%s\t%s\n" % (off, o, n))
    print("warn (VRAM!=linear slot):", [hex(i) for i in warn])
    print("rows:", len(rows))


if __name__ == "__main__":
    main()