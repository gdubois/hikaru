#!/usr/bin/env python3
"""p6_blobs.py - which HG type-03 label containers are live on a screen.

Each `HG\\x03\\0` blob starts (after a 16-byte header) with `h` u16 RGB555 entries - a
16-colour palette that the game copies verbatim into PAL RAM. So matching that ramp
against a palette dump names the blobs the screen decompressed, and the PAL offset
says which BG palette slot each one owns.

usage: p6_blobs.py PAL.BIN ROM [ROM]
       (PAL.BIN from: mgba_run.py ... --dump palette:0:1024=out.bin)
"""
import re
import struct
import sys


def blobs(rom):
    out = []
    for m in re.finditer(b"HG\x03\x00", rom):
        h = m.start()
        w, hh = struct.unpack("<HH", rom[h + 4:h + 8])
        if 1 <= w <= 512 and 1 <= hh <= 64:
            out.append((h, w, hh))
    return out


def main():
    pal = open(sys.argv[1], "rb").read()
    for rompath in sys.argv[2:]:
        rom = open(rompath, "rb").read()
        all_b = blobs(rom)
        live = []
        for h, w, hh in all_b:
            ramp = rom[h + 16:h + 16 + hh * 2]
            locs = [m.start() for m in re.finditer(re.escape(ramp), pal)]
            if locs:
                live.append((h, w, hh, locs))
        print("# %s: %d HG03 blobs, %d live in this palette" % (rompath, len(all_b), len(live)))
        for h, w, hh, locs in live:
            print("%06X  %4dx%-3d  pal@%s" % (h, w, hh, " ".join("%03X(p%d)" % (l, l // 32) for l in locs[:4])))


if __name__ == "__main__":
    main()
