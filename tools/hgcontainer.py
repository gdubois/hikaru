#!/usr/bin/env python3
"""hgcontainer.py - decode the HG containers the lesson-band event record names.

The event record at 0x2D5150 (opcode `00 00 00 F0` + four bus pointers +
self-pointer) names one container of each of types 06/02/05/03. This tool parses
all four with the framing measured 2026-12-09 (BandCodec); the negative result -
no stored ルール pixels in any of them - is documented in docs/re/graphics.md
§Rules band, "Container decode attempt".

python3 tools/hgcontainer.py ROM parse 0x5364BC [--recs N]
python3 tools/hgcontainer.py ROM render 0x48CD94 --out DIR   # type-05 layouts
python3 tools/hgcontainer.py ROM palette 0x324890

Measured grammar (16-byte header, "HG" + u8 type):
  type-03  00 00 | u16 w | u16 h | 8 zero; payload = h x u16 RGB555 ramp
           (hg03.py grammar). Band ink (57,65,74) = index 5 read as BGR555
           (0x1D09); index 1 = (16,16,16). Ramp only, no pixels.
  type-06  u16 0 | u16 cnt | u16 f8 | CD x6; records = cnt x 8 B
           {u16 slot, u16 width, u32 z}; f8==2 puts (x,y) in z. Target
           0x5364BC: (0,0),(0,11),(1,10),(2,11),(3,10) - metrics, no pixels.
  type-02  CD variant byte at +3; u16 A | B | C | D | E; CD CD; then A x 8 B
           entries. size == 16+8*A for all 256 records of the 0x448CB4-0x44AD14
           cluster. Entries are small-integer geometry: u32 pair whose second
           u16 & 0x3FF == B. Target 0x4492CC is A=1 (one entry). No 4bpp/RLE
           payload exists in any record of the cluster.
  type-05  u16 1 | u8 cnt | CD | u16 f8 | u16 fa | u16 cnt2 | CD CD; table =
           cnt2 x (u32 off, u32 len). Target 0x48CD94: 8 runs of 0x1000;
           payload mostly zero, sparse 0xE8-0xFD bytes from +0x4BF per run,
           tick/stripe noise at every canvas width tried (see render). Second
           container 0x494DE4: 6 runs of 0x80 = sparse blobs, not 16x16 tiles.
           gbagfx.lz77_blocks is empty over 0x48CD94-0x495000: not LZ either.
"""
import argparse
import os
import struct
import sys

from PIL import Image

MAGIC = b"HG"


def _hdr(rom, off):
    assert rom[off:off + 2] == MAGIC, "%06X: not an HG header" % off
    t = rom[off + 2]
    return t, struct.unpack_from("<HHHHH", rom, off + 4)


def parse(rom, off, nrec=None):
    t, f = _hdr(rom, off)
    if t == 3:
        w, h = f[0], f[1]
        cols = struct.unpack_from("<%dH" % h, rom, off + 16)
        print("%06X type-03 ramp w=%d h=%d, %d B" % (off, w, h, 16 + 2 * h))
        for i, c in enumerate(cols):
            r5, g5, b5 = c & 31, (c >> 5) & 31, (c >> 10) & 31
            print("  [%2d] %04X rgb555=(%3d,%3d,%3d) bgr555=(%3d,%3d,%3d)"
                  % (i, c, r5 * 255 // 31, g5 * 255 // 31, b5 * 255 // 31,
                     b5 * 255 // 31, g5 * 255 // 31, r5 * 255 // 31))
        return
    if t == 6:
        cnt, f8 = f[1], f[2]
        print("%06X type-06 cnt=%d f8=%d" % (off, cnt, f8))
        for i in range(cnt if nrec is None else min(cnt, nrec)):
            slot, wid, z = struct.unpack_from("<HHI", rom, off + 16 + 8 * i)
            print("  rec%d: slot=%d width=%d z=%08X" % (i, slot, wid, z))
        return
    if t == 2:
        assert rom[off + 3] == 0xCD, "%06X: not a type-02 CD record" % off
        a, b, c, d, e = f
        print("%06X type-02 A=%d B=%d C=%d D=%d E=%d (size=16+8A=%d)"
              % (off, a, b, c, d, e, 16 + 8 * a))
        for i in range(a):
            u0, u1 = struct.unpack_from("<II", rom, off + 16 + 8 * i)
            print("  e%d: %s u32=%08X,%08X (u16&3FF=%d, B=%d)"
                  % (i, rom[off + 16 + 8 * i:off + 24 + 8 * i].hex(" "),
                     u0, u1, u1 & 0x3FF, b))
        return
    if t == 5:
        cnt2 = f[4]
        print("%06X type-05 f8=%04X fa=%04X runs=%d" % (off, f[2], f[3], cnt2))
        runs = [struct.unpack_from("<II", rom, off + 16 + 8 * k) for k in range(cnt2)]
        pay = off + 16 + 8 * cnt2
        for k, (o, ln) in enumerate(runs):
            blk = rom[pay + o:pay + o + ln]
            nz = sum(1 for x in blk if x)
            first = next((i for i, x in enumerate(blk) if x), -1)
            print("  run%d: off=%06X len=%06X nz=%d first_nz=%d"
                  % (k, o, ln, nz, first))
        return
    raise SystemExit("%06X: type %02X not handled" % (off, t))


def render(rom, off, out):
    """Type-05 payload: contact sheet of the run under 4bpp/8bpp layouts."""
    t, f = _hdr(rom, off)
    assert t == 5, "%06X is type-02...: render is type-05 only" % off
    cnt2 = f[4]
    runs = [struct.unpack_from("<II", rom, off + 16 + 8 * k) for k in range(cnt2)]
    pay = off + 16 + 8 * cnt2
    os.makedirs(out, exist_ok=True)
    for k, (o, ln) in enumerate(runs):
        blk = rom[pay + o:pay + o + ln]
        for bpp, w in [(4, 64), (4, 128), (8, 64), (8, 128), (8, 256)]:
            px = []
            if bpp == 4:
                for b in blk:
                    px += [b & 15, b >> 4]
            else:
                px = list(blk)
            h = len(px) // w
            if h == 0:
                continue
            im = Image.new("L", (w, h))
            im.putdata([v * (17 if bpp == 4 else 1) for v in px[:w * h]])
            s = max(1, 384 // w)
            im.resize((w * s, h * s), Image.NEAREST).save(
                os.path.join(out, "run%d_%dbpp_w%d.png" % (k, bpp, w)))
    print("wrote %s" % out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("mode", choices=("parse", "render", "palette"))
    ap.add_argument("off", type=lambda x: int(x, 0))
    ap.add_argument("--recs", type=int)
    ap.add_argument("--out", default="work/gfx/bc")
    a = ap.parse_args()
    rom = open(a.rom, "rb").read()
    if a.mode == "render":
        render(rom, a.off, a.out)
    elif a.mode == "palette":
        parse(rom, a.off)
    else:
        parse(rom, a.off, a.recs)


if __name__ == "__main__":
    main()