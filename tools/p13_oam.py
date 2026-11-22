#!/usr/bin/env python3
"""OAM walk + ROM tile match for the in-match chrome (pass 13).

VRAM and OAM dumped at the screenshot frame (`tools/mgba_run.py --dump
vram:0:0x18000=... --dump oam:0:0x400=...`). OBJ tiles live at VRAM 0x10000+ in mGBA's
flat dump. Each 32-byte OBJ tile is looked up verbatim in the ROM tile pool
(0x4FE000-0x4FFB00, see docs/re/graphics.md: loaded verbatim into OBJ VRAM), which gives
the exact tile -> screen map without any zeroing probe.

    python3 tools/p13_oam.py work/gfx/p13_vram.bin work/gfx/p13_oam.bin ROM [--box x:y:w:h]
"""
import argparse
import sys
from collections import defaultdict


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("vram"); ap.add_argument("oam"); ap.add_argument("rom")
    ap.add_argument("--box", help="keep entries whose cell intersects x:y:w:h")
    ap.add_argument("--pool", default="0:0", help="ROM range to index (0:0 = whole ROM)")
    a = ap.parse_args()
    vram = open(a.vram, "rb").read()
    oam = open(a.oam, "rb").read()
    rom = open(a.rom, "rb").read()
    lo, hi = [int(v, 0) for v in a.pool.split(":")]
    hi = hi or len(rom)
    blank = b"\0" * 32
    pool = {}
    for off in range(lo, hi - 31):
        blk = rom[off:off + 32]
        if blk != blank:
            pool.setdefault(blk, []).append(off)

    bx = by = bw = bh = 0
    if a.box:
        bx, by, bw, bh = [int(v, 0) for v in a.box.split(":")]
    hits = defaultdict(list)
    for i in range(128):
        y, attr, w3 = (int.from_bytes(oam[i * 8 + j * 2:i * 8 + j * 2 + 2], "little")
                       for j in (1, 2, 3))
        tile, x, y = w3 & 0x3FF, w3 & 0x1FF, y & 0xFF
        if (attr >> 13) & 3 == 3:          # disabled
            continue
        y &= 0xFF
        if y > 128:
            y -= 256
        size = (attr >> 14) & 3            # 0=8x8 1=16x16 2=32x32 3=64x64
        wh = 8 << size
        shape = (attr >> 12) & 1           # wide/tall variant
        ww = wh * (2 if (shape and size in (1, 2)) else 1)
        hh = wh * (2 if (shape and size == 2) else 1)
        if a.box and not (x < bx + bw and x + ww > bx and y < by + bh and y + hh > by):
            continue
        for ty in range(hh // 8):
            for tx in range(ww // 8):
                base = tile + (0x20 if shape and size == 1 else 0)
                voff = 0x10000 + ((base + ty * 0x20 + tx) % 1024) * 32
                for off in pool.get(vram[voff:voff + 32], ()):
                    hits[off].append((x + tx * 8, y + ty * 8, i, tile, size,
                                      (attr >> 12) & 3, (attr >> 10) & 0xF))
    for off in sorted(hits):
        for (x, y, i, t, size, shape, pal) in hits[off]:
            print("0x%06X screen(%3d,%3d) oam#%d tile %s %dx%d shape%d pal%d"
                  % (off, x, y, i, t, 8 << size, 8 << size, shape, pal))
    print("%d distinct ROM tiles matched in pool" % len(hits))


if __name__ == "__main__":
    main()
