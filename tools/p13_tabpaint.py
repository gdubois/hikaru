#!/usr/bin/env python3
"""Repaint the six in-match tab labels (16x16 px each) with English lettering.

Each label is 4 chunky 4bpp 8x8 tiles in ROM at a 0x80 pitch, laid out TL,TR,BL,BR:
byte probes (tmp/p13_where.py) put ROM 0x4F5980's first byte at screen (192,27) and
+0x20/+0x40/+0x60 at (200,27)/(192,35)/(200,35) - the 初 cell. Low nibble = left pixel.

The tile bytes are edited in tile space, so no screen->tile map is needed: plate
background and shading are kept, only pixels the Japanese glyph inked are cleared,
then the English caps are drawn with the same ink index.

    python3 tools/p13_tabpaint.py ROM out.tsv|out.gba

Regenerating patches/gfx_tabs.tsv: run this on a build made **without** the tab stage
(drop `patches/gfx_tabs.tsv` from build.py's stage list, build, generate, restore) -
against an already-painted build it finds nothing to change.
"""
import sys
from collections import Counter

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from gfx5x7 import FONT3

# ROM block base, words top/bottom (decisions.md ruling 10: full words, stacked)
LABELS = [
    (0x4F5C00, "PASS", None),   # パス
    (0x4F5B80, "END", "GAME"),  # 終局
    (0x4F5B00, "GIVE", "UP"),   # 投了
    (0x4F5A80, "PA", "USE"),    # 中断
    (0x4F5A00, "UN", "DO"),     # 待った
    (0x4F5980, "SET", "UP"),    # 初手
]
PITCH, GW, ROWS = 4, 3, 6     # 3 px caps at 4 px pitch -> 4 letters in 16 px
LINES = {1: [5], 2: [2, 9]}    # top row of the line(s) inside the 16 px cell


def tile_idx(d):
    return [[(d[r * 4 + c // 2] >> (4 * (c & 1))) & 15 for c in range(8)]
            for r in range(8)]


def main():
    rom = bytearray(open(sys.argv[1], "rb").read())
    out_path = sys.argv[2]
    orig, last = {}, {}

    for base, top, bot in LABELS:
        tiles = [rom[base + k * 0x20:base + k * 0x20 + 32] for k in range(4)]
        pix = {}   # (x,y) in the 16x16 cell -> (tile index, index value)
        for k, t in enumerate(tiles):
            for r, row in enumerate(tile_idx(t)):
                for c, v in enumerate(row):
                    pix[(k % 2) * 8 + c, (k // 2) * 8 + r] = (k, v)
        cnt = Counter(v for _, v in pix.values())
        bg = cnt.most_common(1)[0][0]
        ink = cnt.most_common(2)[1][0]
        words = [top] + ([bot] if bot else [])
        new = {(x, y): bg for (x, y), (_, v) in pix.items() if v != bg}
        for w, y in zip(words, LINES[len(words)]):
            x0 = (16 - ((len(w) - 1) * PITCH + GW)) // 2
            for i, ch in enumerate(w):
                g = FONT3[ch]
                for gy in range(ROWS):
                    for gx in range(GW):
                        if g[gy][gx] == "#":
                            new[(x0 + i * PITCH + gx, y + gy)] = ink
        for (x, y), val in new.items():
            k = pix[(x, y)][0]
            off = base + k * 0x20 + (y % 8) * 4 + (x % 8) // 2
            shift = 4 * (x & 1)
            orig.setdefault(off, rom[off])
            rom[off] = rom[off] & ~(0xF << shift) | (val << shift)
            last[off] = rom[off]
        print("%s bg=%d ink=%d words=%s" % (hex(base), bg, ink, words))

    merged = []
    for o in sorted(orig):
        if orig[o] == last[o]:
            continue
        if merged and o == merged[-1][-1] + 1:
            merged[-1].append(o)
        else:
            merged.append([o])
    if out_path.endswith(".tsv"):
        with open(out_path, "w", encoding="ascii") as f:
            f.write("# rom_offset\told_hex\tnew_hex\n")
            for r in merged:
                f.write("%d\t%s\t%s\n" % (
                    r[0],
                    "".join("%02X" % orig[a] for a in r),
                    "".join("%02X" % last[a] for a in r)))
    else:
        open(out_path, "wb").write(rom)
    print("%d bytes in %d runs -> %s"
          % (sum(map(len, merged)), len(merged), out_path))


if __name__ == "__main__":
    main()
