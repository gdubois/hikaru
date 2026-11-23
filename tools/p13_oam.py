#!/usr/bin/env python3
"""OAM walk + ROM tile match: which ROM art paints which OBJ on screen.

VRAM and OAM dumped at the screenshot frame (`tools/mgba_run.py --dump
vram:0:0x18000=... --dump oam:0:0x400=...`). OBJ tiles live at VRAM 0x10000+ in mGBA's
flat dump. Each 32-byte OBJ tile is looked up verbatim in the ROM tile pool
(0x4FE000-0x4FFB00, see docs/re/graphics.md: loaded verbatim into OBJ VRAM; pass
`--pool 0:0` to search the whole ROM), which gives the exact tile -> screen map
without any zeroing probe.

No hits means the OBJ's tiles are RAM-built (the in-match HUD rows at y26, 16x16,
pal 8, are the game's own system font - decompressed into VRAM, not a ROM blob).
Blank VRAM blocks and aliased tile indices give no hit or a spurious one, so treat
single odd-offset hits as noise.

    python3 tools/p13_oam.py work/gfx/p26/vram.bin work/gfx/p26/oam.bin ROM [--box x:y:w:h]
"""
import argparse
import sys
from collections import defaultdict

SHAPE = [{0: (8, 8), 1: (16, 16), 2: (32, 32), 3: (64, 64)},
         {0: (16, 8), 1: (32, 8), 2: (32, 16), 3: (64, 32)},
         {0: (8, 16), 1: (8, 32), 2: (16, 32), 3: (32, 64)}]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("vram"); ap.add_argument("oam"); ap.add_argument("rom")
    ap.add_argument("--box", help="keep entries whose cell intersects x:y:w:h")
    ap.add_argument("--pool", default="0x4FE000:0x4FFB00",
                    help="ROM range to index (default: the OBJ tile pool)")
    ap.add_argument("--1d", dest="oned", action="store_true",
                    help="1D OBJ mapping (DISPCNT bit6) instead of 2D")
    a = ap.parse_args()
    vram = open(a.vram, "rb").read()
    oam = open(a.oam, "rb").read()
    rom = open(a.rom, "rb").read()
    lo, hi = [int(v, 0) for v in a.pool.split(":")]
    hi = hi or len(rom)
    blank = b"\0" * 32
    pool = {}
    for off in range(lo, hi - 31):           # unaligned: art blobs sit at odd offsets
        blk = rom[off:off + 32]
        if blk != blank:
            pool.setdefault(blk, []).append(off)

    bx = by = bw = bh = 0
    if a.box:
        bx, by, bw, bh = [int(v, 0) for v in a.box.split(":")]
    hits = defaultdict(list)
    for i in range(128):
        a0, a1, a2 = (int.from_bytes(oam[i * 8 + j * 2:i * 8 + j * 2 + 2], "little")
                      for j in (0, 1, 2))
        # GBA layout (gbadoc/tonc, matches mGBA's ObjAttributes accessors):
        # attr0 y:0-7 rot:8 dbl:9 mode:10-11 mosaic:12 colors:13 shape:14-15;
        # attr1 x:0-8 rotidx:9-13 yflip:12 xflip:13 size:14-15.
        shape, size = (a0 >> 14) & 3, (a1 >> 14) & 3
        if shape == 3:                     # shape 11b = disabled, nothing drawn
            continue
        y, x, tile = a0 & 0xFF, a1 & 0x1FF, a2 & 0x3FF
        if y >= 160:
            y -= 256                       # wrap: 255 means y = -1
        if x >= 240:
            x -= 512
        ww, hh = SHAPE[shape][size]
        if a.box and not (x < bx + bw and x + ww > bx and y < by + bh and y + hh > by):
            continue
        if a0 & 0x2000:                  # 256-colour OBJs: 64-byte tiles, not 4bpp
            print("oam#%-3d (%3d,%3d) %dx%d 8bpp tile %03X - skipped" % (i, x, y, ww, hh, tile))
            continue
        row = (ww // 8) if a.oned else 0x20
        for ty in range(hh // 8):
            for tx in range(ww // 8):
                voff = 0x10000 + ((tile + ty * row + tx) % 1024) * 32
                for off in pool.get(vram[voff:voff + 32], ()):
                    hits[off].append((x + tx * 8, y + ty * 8, i, tile, ww, hh,
                                      (a2 >> 12) & 0xF))
    for off in sorted(hits):
        for (x, y, i, t, ww, hh, pal) in hits[off]:
            print("0x%06X screen(%3d,%3d) oam#%d tile %03X %dx%d pal%d"
                  % (off, x, y, i, t, ww, hh, pal))
    print("%d distinct ROM tiles matched in pool" % len(hits))


if __name__ == "__main__":
    main()
