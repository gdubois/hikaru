#!/usr/bin/env python3
"""p16_objmap.py - OAM walk + VRAM/ROM tile lookup with a correct attribute decode.

tools/p13_oam.py re-binds `y` while decoding (so every entry reports tile 0) and
tools/p16_objmap.py used to take the x coordinate from attr2. Both mis-place OBJs.
This one decodes GBA OAM properly and prints each OBJ's screen box, its VRAM tile
range and where those bytes sit in the ROM (verbatim) or nowhere (the OBJ art came
out of a container). OBJ tile data starts at VRAM 0x10000 in mGBA's flat
0x18000-byte dump; the 8bpp flag is bit 12 of the SECOND attribute word.

    python3 tools/p16_objmap.py VRAM.BIN OAM.BIN ROM [--box x:y:w:h] [--pool lo:hi]
"""
import argparse
from collections import defaultdict

ap = argparse.ArgumentParser()
ap.add_argument("vram")
ap.add_argument("oam")
ap.add_argument("rom")
ap.add_argument("--box", help="keep OBJ whose box intersects x:y:w:h")
ap.add_argument("--pool", default="0:0", help="ROM range to index (0:0 = whole ROM)")
a = ap.parse_args()

vram = open(a.vram, "rb").read()
oam = open(a.oam, "rb").read()
rom = open(a.rom, "rb").read()
lo, hi = (int(v, 0) for v in a.pool.split(":"))
hi = hi or len(rom)
pool = defaultdict(list)
for off in range(lo, hi - 31):
    blk = rom[off:off + 32]
    if blk.strip(b"\0"):
        pool[blk].append(off)

bx = by = -1
bw = bh = 1 << 20
if a.box:
    bx, by, bw, bh = (int(v, 0) for v in a.box.split(":"))
for i in range(128):
    a0, a1, a2 = (int.from_bytes(oam[i * 8 + j * 2:i * 8 + j * 2 + 2], "little")
                  for j in (0, 1, 2))
    if not (a0 or a1 or a2):
        continue                                   # blank entry
    # GBA OAM: attr0 y(0-7) rot/scale sel(8-9) yflip(12) xflip(13) size(14-15);
    # attr1 x(0-8) rot/sel(9-10) mosaic(11) 8bpp(12) double-or-wide(13);
    # attr2 tile(0-9) pal(10-11) prio(12-13)
    size = (a0 >> 14) & 3
    wide = (a1 >> 13) & 1                          # square: doubled; else: wide
    w = h = 8 << size
    if size:
        w *= 1 + wide
    elif wide:
        w = h = 16
    tile = a2 & 0x3FF
    bpp8 = (a1 >> 12) & 1
    x, y = a1 & 0x1FF, a0 & 0xFF
    if not (bx <= x + w and x <= bx + bw and by <= y + h and y <= by + bh):
        continue
    step = 0x40 if bpp8 else 0x20
    srcs = []
    for ry in range(h // 8):
        for rx in range(w // 8):
            v = 0x10000 + (tile + ry * 32 + rx * (2 if bpp8 else 1)) * step
            hit = [] if bpp8 else pool.get(vram[v:v + 0x20], [])
            srcs.append("%05X:%s" % (v, ",".join(hex(o) for o in hit[:3]) or "-"))
    print("obj#%-3d box(%3d,%3d) %2dx%-2d tile%03X %dbpp pal%d prio%d yflip%d xflip%d "
          "rot%02X %s" % (i, x, y, w, h, tile, 8 if bpp8 else 4, (a2 >> 10) & 3,
                          (a2 >> 12) & 3, (a0 >> 13) & 1, (a0 >> 12) & 1,
                          (a0 >> 8) & 3, " ".join(srcs[:16])))
