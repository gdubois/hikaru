#!/usr/bin/env python3
"""Ruling 36 follow-up: drop the dead mode-button plates on the LIVE name-entry
keypad art (pass 71).

pass 70 painted the kana-mode art blob, but the engine's art operands (repointed in
pass 70 to 0x083E9044) feed the A-Z-mode button row from raw tiles - mapped by a
tile-aligned zeroing sweep at f4600 (boot mode, the only mode the patched engine
reaches). The three dead-cell label/plate tiles and the plate chrome tile groups are
blanked to their face index. The confirm cell's JP 決定 glyph is replaced by `OK`:
pass 71's "double-drawn, lettering ghosts" note was a sweep artefact - its windows
ran at 0x3E9040+0x20k while the HG-04 payload grid (header 0x3E9044 + 16) is
0x3E9054+0x20k, so every window straddled two tiles and each lettered half-tile
showed up at two screen cells. Swept on the payload grid the glyph is eight
single-drawn 8x8 tiles (CONFIRM); lettering it is a plain tile edit.

    python3 tools/gfx_platedrop.py <post-text rom> out.tsv

The label windows sit on the HG-04 payload grid (`0x3E9054 + 0x20k`, header
`0x3E9044` + 16); the f4600 sweep maps every on-grid 0x20 window to exactly one
8x8 cell (`work/qa/p75/sweepA.log`), so a window blanks one cell, never half of
two. The plate DIVIDERS are left alone: they live in the 8bpp record at
`0x3DA054` (blocks `0x3DA064 + 0x40k`) and are shared with the kept confirm
cell - pass 71's "CHROME" list stepped 0x20 through `0x3E2BF4-0x3E2E54`, off
that grid, which is what left the light streak and stray dashes in the shipped
button row. The panel outlines survive every sweep tried (0x2CE900-0x2D1000,
0x3E0000-0x3EA000, 0x354000-0x354600, 0x68000-0x69400): engine-drawn furniture.
"""
from collections import Counter
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
sys.path.insert(0, __file__.rsplit("/", 1)[0] + "/shared/tools")


# dead-cell label tiles (3 JP mode buttons, x112-208 of the button row), on the
# payload grid: address DESCENDS as screen x ascends, y152-159 block first then
# y144-151. 0x3E91B4/0x3E91D4 and 0x3E9474 are referenced by several cells, all
# inside the same dead span, so blanking them cannot touch a kept cell.
LABELS = [0x3E90F4, 0x3E9114, 0x3E9134, 0x3E9154, 0x3E9174, 0x3E9194, 0x3E91B4,
          0x3E91D4, 0x3E91F4, 0x3E9214,
          0x3E9394, 0x3E93B4, 0x3E93D4, 0x3E93F4, 0x3E9414, 0x3E9434, 0x3E9454,
          0x3E9474, 0x3E9494, 0x3E94B4, 0x3E94D4]
# confirm cell (決定): 8x8 tiles on the record's payload grid, screen y144-151 then
# y152-159, and within a row address DESCENDS as screen x ascends (x208/216/224/232).
# The whole 32x16 box is x208-240 - the label is drawn into it, nothing else lives
# in these tiles (373 of their 512 nibbles are index 0).
CONFIRM = [0x3E9374, 0x3E9354, 0x3E9334, 0x3E9314,
           0x3E90D4, 0x3E90B4, 0x3E9094, 0x3E9074]
OK = "OK"                       # glossary: 決定 = OK (pass 12 repainted it so too)
OK_X, OK_Y, OK_SCALE, OK_INK = 213, 145, 2, 15
# 22x14 px at 2x, centred in the tile box; 15 is the JP glyph's own brightest index
# (white on this plate - no edge/antialias, the house label style here is solid ink)

def nibbles(rom, o):
    return [(rom[o + p // 2] >> (4 * (p & 1))) & 0xF for p in range(64)]

def paint_ok(rom):
    """House 5x7 font scaled to OK_SCALE, drawn into the CONFIRM tile grid."""
    from gfx_font import GLYPHS
    for n, ch in enumerate(OK):
        for gy, row in enumerate(GLYPHS[ch]):
            for gx, bit in enumerate(row):
                if bit == ".":
                    continue
                for dy in range(OK_SCALE):
                    for dx in range(OK_SCALE):
                        x, y = (OK_X + (n * 6 + gx) * OK_SCALE + dx,
                                OK_Y + gy * OK_SCALE + dy)
                        o = CONFIRM[(y - 144) // 8 * 4 + (x - 208) // 8]
                        p = (y - 144) % 8 * 8 + (x - 208) % 8
                        b = rom[o + p // 2]
                        rom[o + p // 2] = ((b & 0x0F) | OK_INK << 4) if p & 1 else ((b & 0xF0) | OK_INK)


def main():
    rom = bytearray(open(sys.argv[1], "rb").read())
    for o in LABELS + CONFIRM:
        m = Counter(nibbles(rom, o)).most_common(1)[0][0]
        rom[o:o + 32] = bytes([m | m << 4] * 32)
    paint_ok(rom)
    orig = bytes(open(sys.argv[1], "rb").read())
    rows = []
    for o in sorted({o + k for o in LABELS + CONFIRM for k in range(32)}):
        if orig[o] != rom[o]:
            rows.append((o, "%02X" % orig[o], "%02X" % rom[o]))
    runs = []
    for o, a, b in rows:
        if runs and runs[-1][0] + len(runs[-1][1]) // 2 == o:
            runs[-1][1] += b
            runs[-1][2] += a
        else:
            runs.append([o, b, a])
    with open(sys.argv[2], "w", encoding="ascii") as f:
        f.write("# rom_offset\told_hex\tnew_hex\n")
        for o, b, a in runs:
            f.write("%d\t%s\t%s\n" % (o, a, b))
    print("%d bytes in %d runs -> %s" % (sum(len(b) // 2 for _, b, _ in runs), len(runs), sys.argv[2]))


if __name__ == "__main__":
    main()
