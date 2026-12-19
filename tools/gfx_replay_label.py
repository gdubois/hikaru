#!/usr/bin/env python3
"""gfx_replay_label.py - repaint the GAMES-page replay-button word run as REPLAY.
The record-replay list (route tools/routes/record_games.txt, frame f10400) draws its
replay button label from one contiguous 384 B ROM run at 0x4deb4c: a 48x16 canvas as
12 8x8 4bpp tiles, re-uploaded verbatim every frame (VRAM 0x111C0 == ROM bytes at
f10400). The JP source word is 棋譜再生 (4 glyphs); on the EN build patches/gfx_kifu.tsv
rows 31-40 partially blanked the run (col-0 tile zeroed, stray 0x70/0x77 nibble pairs
left in tile 5), which reads as the garbled 譜再生 - a half-finished blanking, not an
atlas mis-map (pass-218 measurement, docs/passes/). This stage repaints the whole run
as the English action term REPLAY (glossary.md row 50: 棋譜 -> GAMES, candidates
KIFU/REPLAY; the button replays the selected record) in the page's narrow half-width
5x7 caps (same face as the END/GAMES button labels, pitch 6), 35 px wide in the 48 px
cell - no fitting-ladder step needed. Ink = window palette index 7, measured as the
255 core white (same as the JP word core and the END label); index 0 transparent.
Tile-to-screen mapping is objmap row-major: obj#23
(32x16) supplies screen cols 0-3 (tiles 4-7 row 0, 8-11 row 1), obj#22 (16x16) cols 4-5
(tiles 0-1 row 0, 2-3 row 1); left pixel of a nibble pair = low nibble.

python3 tools/gfx_replay_label.py ROM --tsv patches/gfx_replay_label.tsv
python3 tools/gfx_replay_label.py ROM --scratch work/gfx/p218/scratch_label.gba
python3 tools/gfx_replay_label.py ROM --preview work/gfx/p218/replay_word_8x.png
"""
import argparse

import _boot  # noqa: F401
from gfx_font import GLYPHS  # noqa: E402

WORD_OFF = 0x4deb4c      # 48x16 word canvas run (12 8x8 tiles, 384 B)
RUN = 384
W, H = 48, 16
WORD = "REPLAY"
PITCH = 6                # 5 px glyph + 1 px gap: the page's half-width button face
INK, BG = 7, 0           # window palette: idx 7 = 255 core white (measured ramp 3..7 =
                         # 222..255; JP word core and the END label both read 255)


def render_grid():
    """16x48 palette grid: WORD centred, 7 px caps on row 4 (JP ink centred row 7)."""
    grid = [[BG] * W for _ in range(H)]
    x0 = (W - (len(WORD) * PITCH - 1)) // 2
    for i, ch in enumerate(WORD):
        glyph = GLYPHS[ch]
        for gy, row in enumerate(glyph):
            for gx, px in enumerate(row):
                if px == "#":
                    grid[4 + gy][x0 + i * PITCH + gx] = INK
    return grid


def _cell_tile(cx, cy):
    """Screen 8x8 cell (col, row) -> run tile index (objmap row-major, see docstring)."""
    if cy == 0:
        return 4 + cx if cx < 4 else cx - 4
    return 8 + cx if cx < 4 else cx - 4 + 2


def encode_run(grid):
    """The 384-byte run: tiles per _cell_tile, left pixel of a pair = low nibble."""
    out = bytearray(RUN)
    for cy in range(2):
        for cx in range(W // 8):
            t = _cell_tile(cx, cy)
            for r in range(8):
                for c in range(8):
                    v = grid[cy * 8 + r][cx * 8 + c]
                    j = t * 32 + r * 4 + (c >> 1)
                    out[j] = (out[j] & (0x0F if c & 1 else 0xF0)) | (v << ((c & 1) * 4))
    return bytes(out)


def decode_run(run):
    """Inverse of encode_run: 16x48 palette grid (painter self-check + tests)."""
    grid = [[BG] * W for _ in range(H)]
    for cy in range(2):
        for cx in range(W // 8):
            t = _cell_tile(cx, cy)
            for r in range(8):
                for c in range(8):
                    b = run[t * 32 + r * 4 + (c >> 1)]
                    grid[cy * 8 + r][cx * 8 + c] = (b >> ((c & 1) * 4)) & 0x0F
    return grid


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("--tsv", help="write the gfx_labels-style row for the run")
    ap.add_argument("--scratch", help="write ROM with the run painted")
    ap.add_argument("--preview", help="write an 8x PNG of the painted canvas")
    ap.add_argument("--idx", type=int, default=INK,
                    help="palette index for the ink (window palette group probe)")
    a = ap.parse_args()

    grid = render_grid()
    inkv = a.idx
    if a.idx != INK:
        grid = [[inkv if v == INK else v for v in row] for row in grid]
    assert decode_run(encode_run(grid)) == grid, "tile mapping did not round-trip"
    ink_cols = [x for x in range(W) if any(grid[y][x] == inkv for y in range(H))]
    ink_rows = [y for y in range(H) if any(grid[y][x] == inkv for x in range(W))]
    assert ink_cols[0] == (W - (len(WORD) * PITCH - 1)) // 2 and \
        ink_cols[-1] == ink_cols[0] + len(WORD) * PITCH - 2
    assert min(ink_rows) >= 0 and max(ink_rows) < H

    rom = bytearray(open(a.rom, "rb").read())
    old = bytes(rom[WORD_OFF:WORD_OFF + RUN])
    new = encode_run(grid)
    if a.tsv:
        with open(a.tsv, "w", encoding="utf-8", newline="\n") as f:
            f.write("# rom_offset\told_hex\tnew_hex - GAMES replay button word run "
                    "0x4deb4c repainted REPLAY (tools/gfx_replay_label.py)\n")
            f.write("%d\t%s\t%s\n" % (WORD_OFF, old.hex(), new.hex()))
        print("wrote %s (1 row, %d bytes)" % (a.tsv, RUN))
    if a.scratch:
        rom[WORD_OFF:WORD_OFF + RUN] = new
        open(a.scratch, "wb").write(rom)
        print("wrote %s (REPLAY word run)" % a.scratch)
    if a.preview:
        from PIL import Image
        pal = [0x0, 0x5ef7, 0x6f7b, 0x7fff, 0x1cb1, 0x20b8, 0x20df, 0x4626,
               0x6308, 0x7fec, 0x1cb1, 0x20df, 0x51a8, 0x76c0, 0x318c, 0x6739]
        img = Image.new("RGB", (W, H), (160, 160, 160))
        img.putdata([pal[v] if v else (160, 160, 160) for row in grid for v in row])
        img.resize((W * 8, H * 8), Image.NEAREST).save(a.preview)
        print("wrote %s" % a.preview)
    if not (a.tsv or a.scratch or a.preview):
        print("nothing to do: pass --tsv, --scratch or --preview")


if __name__ == "__main__":
    main()