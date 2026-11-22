#!/usr/bin/env python3
"""Locate on-screen art: zero a ROM window, cold-boot mGBA, diff the frame.

    python3 tools/mgba_sweep.py "build/Hikaru no Go (English).gba" \
        --route tools/routes/options.txt --frames 6000 --shot 5500 \
        [--from 0 --to 0x200000 --step 0x2000]

Cold boot is mandatory: the game stages code and art into RAM at boot, so a
savestate run is immune to ROM edits (measured, docs/re/graphics.md). mGBA does a
6000-frame route in ~1.2 s, so a whole-ROM 8 KB sweep costs minutes, unlike Mesen.
The ROM is copied to work/gfx/sweep_tmp.gba so no .sav sits beside it (SRAM autoload
would otherwise change the boot). Every window that changes the frame is printed
with a changed-pixel count and the diff bbox; code windows show up as whole-frame
garbage, art windows as a small bbox.
"""
import argparse
import os
import sys

from PIL import ImageChops

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mgba_run import capture, plan_of  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("--route", required=True)
    ap.add_argument("--frames", type=int, required=True)
    ap.add_argument("--shot", type=int, required=True)
    ap.add_argument("--from", dest="frm", type=lambda x: int(x, 0), default=0)
    ap.add_argument("--to", dest="to", type=lambda x: int(x, 0), default=0)
    ap.add_argument("--step", type=lambda x: int(x, 0), default=0x2000)
    ap.add_argument("--set", dest="fill", type=lambda x: int(x, 0), default=0)
    a = ap.parse_args()

    rom = bytearray(open(a.rom, "rb").read())
    if not a.to:
        a.to = len(rom)
    plan = plan_of(a.route)
    os.makedirs("work/gfx", exist_ok=True)
    tmp = "work/gfx/sweep_tmp_%d.gba" % os.getpid()  # unique, so sweeps can run at once

    open(tmp, "wb").write(rom)
    base = capture(tmp, a.frames, plan, a.shot)
    n = sum(1 for p in ImageChops.difference(base, capture(tmp, a.frames, plan, a.shot))
            .getdata() if p != (0, 0, 0))
    print("route %s: cold boot reproducible, %d px differ" % (a.route, n), flush=True)
    base.save("work/gfx/sweep_base_%d.png" % os.getpid())

    for off in range(a.frm, a.to, a.step):
        img = bytearray(rom)
        img[off:off + a.step] = bytes([a.fill]) * a.step
        open(tmp, "wb").write(img)
        try:
            diff = ImageChops.difference(base, capture(tmp, a.frames, plan, a.shot))
        except RuntimeError:  # header/vectors zeroed: the ROM will not even load
            print("0x%06X +0x%-6X LOAD FAILED" % (off, a.step), flush=True)
            continue
        box = diff.getbbox()
        if box:
            px = sum(1 for p in diff.getdata() if p != (0, 0, 0))
            print("0x%06X +0x%-6X %6d px  bbox %s" % (off, a.step, px, box), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
