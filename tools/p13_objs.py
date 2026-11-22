#!/usr/bin/env python3
"""Render the OBJ sprites that a dumped frame draws, with their ROM sources.

OAM layout (GBA): attr0 +0 y|mode|mosaic|shape|yflip|xflip|size, attr1 +2 x,
attr2 +4 tile|pal|prio|flips, attr3 +6 affine. OBJ VRAM 2D mapping:
vram = 0x10000 + ((tile & 0x1F) + (tile >> 5) * 32) * 32.
Tiles are 4bpp chunky in ROM art form? No - OBJ VRAM holds planar 4bpp GBA tiles,
which the game loads verbatim from ROM (see docs/re/graphics.md), so a ROM search
of the tile bytes gives the paintable offset.

  python3 tools/p13_objs.py --vram work/gfx/p13_vram.bin --oam work/gfx/p13_oam.bin \
      --pal work/gfx/p13_pal.bin --rom "build/Hikaru no Go (English).gba" \
      --band 0,0,240,44 --out work/gfx/p13_objs.png [--zoom 3]
"""
import argparse
import struct

SIZE = [(8, 8), (16, 16), (32, 32), (64, 64)]


def tile4bpp_planar(d):
    """-> 8x8 index list, MSB = left pixel."""
    return [sum((d[8 * p + y] >> (7 - x) & 1) << p for p in range(4))
            for y in range(8) for x in range(8)]


def main():
    ap = argparse.ArgumentParser()
    for f in ("vram", "oam", "pal", "rom"):
        ap.add_argument("--" + f, required=True)
    ap.add_argument("--band", default="", help="x,y,w,h screen window to keep")
    ap.add_argument("--out", required=True)
    ap.add_argument("--zoom", type=int, default=3)
    a = ap.parse_args()

    vram = open(a.vram, "rb").read()
    oam = open(a.oam, "rb").read()
    pal = open(a.pal, "rb").read()
    if len(pal) >= 0x400:      # full PRAM dump: OBJ banks start at 0x200
        pal = pal[0x200:]
    rom = open(a.rom, "rb").read()
    bx, by, bw, bh = (int(x) for x in a.band.split(",")) if a.band else (0, 0, 240, 160)

    objs = []
    for i in range(128):
        a0, a1, a2, _ = struct.unpack_from("<4H", oam, i * 8)
        if (a0 >> 8) & 3 == 2:            # OBJ disabled
            continue
        y, x = a0 & 0xFF, a1 & 0x1FF
        h, w = SIZE[(a0 >> 14) & 3]
        if (a0 >> 11) & 1:               # affine double size
            w *= 2
            h *= 2
        if x >= 240:
            x -= 512
        if y >= 160:
            y -= 256
        if x + w <= bx or y + h <= by or x >= bx + bw or y >= by + bh:
            continue
        objs.append((x, y, w, h, a2 & 0x3FF, (a2 >> 10) & 0xF, (a2 >> 12) & 3,
                     (a2 >> 14) & 1, (a2 >> 15) & 1, i))

    print("%d OBJs in band" % len(objs))
    W = sum(o[2] for o in objs) or 1
    from PIL import Image
    gap = 2
    W = max((o[2] for o in objs), default=8)
    H = sum(o[3] + gap for o in objs) or 8
    sheet = Image.new("RGB", (W * a.zoom, H * a.zoom))
    px = sheet.load()
    row = 0
    for x, y, w, h, tile, bank, prio, yflip, xflip, idx in objs:
        col = 0
        for ty in range(h // 8):
            for tx in range(w // 8):
                t = tile + tx + ty * 32
                vo = 0x10000 + ((t & 0x1F) + (t >> 5) * 32) * 32
                blk = vram[vo:vo + 32]
                r = rom.find(blk)
                print("obj%-3d (%3d,%3d) %dx%d tile %03X pal %d prio %d vram %05X rom %s"
                      % (idx, x, y, w, h, tile, bank, prio, vo,
                         hex(r) if r >= 0 else "-"))
                idxs = tile4bpp_planar(blk)
                for py in range(8):
                    for pxc in range(8):
                        p = idxs[(7 - py if yflip else py) * 8
                                 + (7 - pxc if xflip else pxc)]
                        c = struct.unpack_from("<H", pal, 2 * (bank * 16 + p))[0]
                        rgb = ((c & 0x1F) * 8, ((c >> 5) & 0x1F) * 8, (c >> 10) * 8)
                        sx, sy = (col + pxc) * a.zoom, (row + py) * a.zoom
                        for yy in range(a.zoom):
                            for xx in range(a.zoom):
                                if sx + xx < sheet.width and sy + yy < sheet.height:
                                    px[sx + xx, sy + yy] = rgb
                col += 8
            row += 8
        row += gap
    sheet.save(a.out)
    print(a.out, sheet.size)


main()
