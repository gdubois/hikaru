#!/usr/bin/env python3
"""ppu_regs.py - real PPU register snapshot at a route frame.

tools/mgba_run.py --probe indexes core.memory.io.u16 by byte offset, but that array is
indexed by 16-bit ELEMENT, so it prints DISPCNT and then the scroll/window registers
(its "BGCNT" columns are BG0HOFF..BG3HOFF). This reads io[byte >> 1].

    python3 tools/ppu_regs.py ROM --route tools/routes/room_hub.txt --frame 7000
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mgba_run as R  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("rom")
ap.add_argument("--route", required=True)
ap.add_argument("--frame", type=int, required=True)
a = ap.parse_args()

NAMES = {0x00: "DISPCNT", 0x08: "BG0CNT", 0x0A: "BG1CNT", 0x0C: "BG2CNT", 0x0E: "BG3CNT",
         0x10: "BG0HOFS", 0x12: "BG0VOFS", 0x14: "BG1HOFS", 0x16: "BG1VOFS",
         0x18: "BG2HOFS", 0x1A: "BG2VOFS", 0x1C: "BG3HOFS", 0x1E: "BG3VOFS",
         0x40: "WIN0H", 0x42: "WIN0V", 0x44: "WININ", 0x4C: "MOSAIC",
         0x50: "BLDCNT", 0x52: "BLDALPHA"}

core = R.mgba.core.load_path(a.rom)
fb = R.mgba.image.Image(*core.desired_video_dimensions())
core.set_video_buffer(fb)
core.reset()
frame = 0
for span, keys in R.plan_of(a.route):
    mask = 0
    for k in keys.split("|"):
        if k in R.KEYS:
            mask |= 1 << getattr(core, R.KEYS[k])
    while span and frame < a.frame:
        core.set_keys(raw=mask)
        core.run_frame()
        span, frame = span - 1, frame + 1
    core.set_keys(raw=0)
while frame < a.frame:
    core.set_keys(raw=0)
    core.run_frame()
    frame += 1

io16 = core.memory.io.u16


def u16(off):                      # mgba indexes io.u16 by byte offset
    return io16[off]
for off, name in sorted(NAMES.items()):
    v = u16(off)
    extra = ""
    if name.endswith("CNT") and off != 0:
        c256 = (v >> (5 if off == 0x0C else 6)) & 1
        extra = (" chars=0x%04X screen=0x%04X %s prio=%d"
                 % ((v >> 2 & 3) * 0x2000, 0x10000 + (v >> 8 & 3) * 0x800,
                    "8bpp" if c256 else "4bpp", v & 3))
    print("%-8s %04X  alt%04X%s" % (name, v, io16[off >> 1], extra))
d = u16(0)
print("DISPCNT bits: mode=%d BG0=%d BG1=%d BG2=%d BG3=%d OBJ=%d OBJ2D=%d blank=%d"
      % ((d >> 0) & 3, (d >> 7) & 1, (d >> 8) & 1, (d >> 9) & 1, (d >> 10) & 1,
         (d >> 11) & 1, (d >> 5) & 1, (d >> 6) & 1))
