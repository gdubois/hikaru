#!/usr/bin/env python3
"""Decode which BG-map entries + tile indices + ROM blocks feed a screen band.

Unlike p14_layermap (which guesses tiles by matching rendered pixels), this reads
the live BG control regs, the screen (map) entries and the tile-data VRAM offset,
then greps the ROM for each tile's raw bytes.

 LD_PRELOAD=tools/mgba-build/mgba-shim.so python3 tools/p16_bgmap.py ROM \
     --route tools/routes/name_entry.txt --frame 6200 --band 0,24,240,16 --bg 1
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mgba_run as R  # noqa: E402
from mgba import ffi  # noqa: E402

SIZES = {0: (256, 256), 1: (512, 256), 2: (512, 512), 3: (1024, 1024)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("--route", default="tools/routes/name_entry.txt")
    ap.add_argument("--frame", type=int, default=6200)
    ap.add_argument("--band", default="0,24,240,16")
    ap.add_argument("--bg", type=int, default=1)
    a = ap.parse_args()

    rom = open(a.rom, "rb").read()
    pool = {}
    for off in range(0, len(rom), 32):
        pool.setdefault(rom[off:off + 32], []).append(off)

    core = R.mgba.core.load_path(a.rom)
    core.reset()
    frame, stop = 0, False
    for span, keys in R.plan_of(a.route):
        mask = 0
        for k in keys.split("|"):
            if k in R.KEYS:
                mask |= 1 << getattr(core, R.KEYS[k])
        for _ in range(span):
            core.set_keys(raw=mask)
            core.run_frame()
            frame += 1
            if frame == a.frame:
                stop = True
                break
        if stop:
            break

    io = core.memory.io.u16
    vram = bytes(ffi.buffer(core._native.video.vram, 0x20000))
    dispcnt = io[0]
    mode = dispcnt & 7
    cbits = ((dispcnt >> 3) & 3) if a.bg < 3 else ((dispcnt >> 4) & 1) * 2
    char_base = {0: 0, 2: 0x4000, 1: 0x8000, 3: 0xC000}[cbits]
    bgcnt = io[(0x08 + 4 * a.bg) // 2]
    map_base = 0x18000 + ((bgcnt >> 8) & 0xF) * 0x800
    sx, sy = SIZES[(bgcnt >> 14) & 3]
    hofs = io[(0x12 + 4 * a.bg) // 2] & 511
    vofs = io[(0x14 + 4 * a.bg) // 2] & 511
    bpp16 = bool(bgcnt & 0x80) or (mode in (4, 5) and a.bg == 2)
    print("f%d BG%d dispcnt %04X mode%d charBase %05X mapBase %05X size %dx%d "
          "scroll(%d,%d) %s" % (frame, a.bg, dispcnt, mode, char_base, map_base,
                                sx, sy, hofs, vofs, "16bpp" if bpp16 else "4bpp"))
    kb = rom.find(vram[map_base:map_base + 0x800])
    print("map blob %05X verbatim in ROM: %s"
          % (map_base, "0x%06X" % kb if kb >= 0 else "no"))

    x0, y0, w, h = (int(v) for v in a.band.split(","))
    tsz = 64 if bpp16 else 32
    seen = {}
    for py in range(y0, y0 + h, 8):
        row = ((py + vofs) % sy) // 8
        line = []
        for px in range(x0, x0 + w, 8):
            col = ((px + hofs) % sx) // 8
            at = map_base + 0x20 * row + 2 * col
            ent = int.from_bytes(vram[at:at + 2], "little")
            idx = ent & 0x3FF
            voff = char_base + idx * tsz
            blk = vram[voff:voff + tsz]
            if tsz == 32:
                hits = tuple(pool.get(blk, ()))
            else:
                off = rom.find(blk)
                hits = (off,) if off >= 0 else ()
            line.append("%03X%s%sp%d%s" % (idx,
                                           "h" if ent >> 10 & 1 else "",
                                           "v" if ent >> 9 & 1 else "",
                                           ent >> 12,
                                           "@%06X" % hits[0] if hits else "?"))
            seen[(idx, ent >> 12, hits[:1])] = 1
        print("y%3d: %s" % (py, " ".join(line)))
    print("%d distinct entries; ROM-resolved: %d"
          % (len(seen), sum(1 for (_i, _p, hh) in seen if hh)))


if __name__ == "__main__":
    main()
