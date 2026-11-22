#!/usr/bin/env python3
"""Repaint the name-entry mode buttons with English lettering.

Tile geometry comes from a tile-aligned zeroing sweep (`tools/mgba_sweep.py --step 0x20`,
windows on the tile grid where `addr % 32 == 0x14`): each window is one 4bpp 8x8 tile and
the sweep prints the box of the pixels it killed. The tile's screen cell is that box
rounded down to the 8 px grid.

    python3 tools/p12_labelpaint.py "build/Hikaru no Go (English).gba" work/qa/sweep_tiles.txt out.gba
"""
from collections import Counter
import re
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from gfx5x7 import FONT6

TILE = re.compile(r"^(0x[0-9A-Fa-f]+) \+0x20\s+\d+ px\s+bbox \((\d+), ?(\d+), ?(\d+), ?(\d+)\)")
BG, INK = 0, 0xE
# line 1 at y144-149, line 2 at y150-155: the face rows the tile map can reach
BOXES = [(112, "HIRA", "GANA"), (144, "KATA", "KANA"), (176, "A-Z", "0-9"), (208, "OK", None)]


def load_tiles(path):
    """ROM tile base -> screen cells, from a tile-aligned fill sweep log.
    A window whose diff spans two cells is one tile the game draws twice (the JP art
    reuses blank tiles), so it is painted at both ends of its bbox. Whole-frame
    windows (code or shared map tiles) are skipped. Bboxes are floored to the 8 px
    tile grid: a partially changed cell reports an origin inside the cell, because
    pixels that already held the fill value show no diff."""
    out = {}
    for line in open(path):
        m = TILE.match(line)
        if not m:
            continue
        x0, y0, x1, y1 = (int(m.group(i)) for i in (2, 3, 4, 5))
        if x1 - x0 > 40 or y1 - y0 > 16:
            continue
        x0 &= ~7
        y0 &= ~7
        cells = [(x0, y0)] if x1 - x0 <= 16 else [(x0, y0), ((x1 - 8) & ~7, y0)]
        out[int(m.group(1), 16)] = cells
    return out


def main():
    rom_path, log, out_path = sys.argv[1:4]
    rom = bytearray(open(rom_path, "rb").read())
    tiles = load_tiles(log)
    missing = set()

    def modal(addr):
        """Index the tile is mostly drawn with - its face colour, so blanking a
        pixel keeps the button looking like a button instead of going black."""
        c = Counter()
        for i in range(32):
            b = rom[addr + i]
            c[b & 15] += 1
            c[b >> 4] += 1
        return c.most_common(1)[0][0]

    blank = {addr: modal(addr) for addr in tiles}

    orig, last, missing = {}, {}, set()

    def put(x, y, idx):
        for addr, cells in tiles.items():
            for cx, cy in cells:
                if cx <= x < cx + 8 and cy <= y < cy + 8:
                    off = addr + (y - cy) * 4 + (x - cx) // 2
                    shift = 4 * ((x - cx) & 1)
                    val = blank[addr] if idx is None else idx
                    orig.setdefault(off, rom[off])
                    rom[off] = rom[off] & ~(0xF << shift) | (val << shift)
                    last[off] = rom[off]
                    return
        missing.add((x, y))
    for bx, top, bot in BOXES:
        for y in range(12):
            for x in range(32):
                put(bx + x, 144 + y, None)
        for word, dy in ((top, 0), (bot or "", 6)):
            if not word:
                continue
            x0 = bx + (32 - ((len(word) - 1) * 6 + 5)) // 2
            for i, ch in enumerate(word):
                g = FONT6[ch]
                for gy in range(6):
                    for gx in range(5):
                        if g[gy][gx] == "#":
                            put(x0 + i * 6 + gx, 144 + dy + gy, INK)

    print("tiles %d, unmapped pixels %d%s"
          % (len(tiles), len(missing),
             " " + str(sorted(missing)[:8]) if missing else ""))
    if missing:
        return 1
    runs = []
    for off in sorted(orig):
        if orig[off] == last[off]:
            continue
        if runs and off == runs[-1][-1] + 1:
            runs[-1].append(off)
        else:
            runs.append([off])
    if out_path.endswith(".tsv"):
        # byte-run diff in patches/gfx_labels.tsv format, for build.py to apply
        with open(out_path, "w", encoding="ascii") as f:
            f.write("# rom_offset\told_hex\tnew_hex\n")
            for r in runs:
                f.write("%d\t%s\t%s\n" % (
                    r[0],
                    "".join("%02X" % orig[a] for a in r),
                    "".join("%02X" % last[a] for a in r)))
    else:
        open(out_path, "wb").write(rom)
    print("%d bytes in %d runs -> %s" % (sum(map(len, runs)), len(runs), out_path))


if __name__ == "__main__":
    main()
