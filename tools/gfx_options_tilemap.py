#!/usr/bin/env python3
"""Pass-104: locate the options-screen BG tilemap by fill-and-shoot.

The options screen (RENAME / END / ERASE DATA + their underlines) is drawn by BG1
(BG1CNT 0x1D0E: charBase 0xC000, SBB=1, 256x256, 4bpp) per bgmap.py's decode, and the
record's bar/label tiles are DMA'd to VRAM 0xC200-0xD140 (gfx_underline_blit.py). But the
BG *tilemap* - the grid of cells the PPU samples - has not been located: bgmap.py's
0x18000+SBB*0x800 formula and mgba_run.region_bytes' "maps live at 0x1C000+" note disagree,
and decoding either region by hand returns hatch/noise, not label rows.

This probe settles it empirically. It routes to the options frame, screenshots a baseline,
then for each candidate 0x800 window: fills the window in mGBA's vramfull buffer with a
solid tile cell, runs ONE frame, screenshots, diffs against the baseline, and restores.
The window whose fill changes the screen is the tilemap; the change's shape/magnitude says
which BG (BG1's labels+bars live in box ~(43,16)-(203,133); the BG2 plate is full-screen).

usage: gfx_options_tilemap.py ROM [--route R] [--frame F] [--fill V]
                                 [--regions HEX,HEX,...] [--out DIR]
  ROM          = base JP ROM (read-only; nothing is written to disk but shots/diffs).
  --fill       = u16 cell value to fill with (default 0x0082 = idx 130, a bar tile).
  --regions    = candidate windows (default the 16 0x800 windows 0x18000-0x1F800).
"""
import argparse
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "tools", "shared", "tools"))
sys.path.insert(0, BASE)
from mgba_env import ensure_env, plan_of, KEYS  # noqa: E402
ensure_env()
from mgba import log as _log  # noqa: E402
import mgba.image  # noqa: E402
import mgba.core  # noqa: E402
from mgba._pylib import ffi  # noqa: E402
from PIL import Image, ImageChops  # noqa: E402

_log.silence()

BG1_BOX = (43, 16, 203, 133)  # regscan killbox: what BG1 paints on the options screen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("--route", default=os.path.join(BASE, "tools/routes/options.txt"))
    ap.add_argument("--frame", type=int, default=5300)
    ap.add_argument("--fill", default="0x0082")
    ap.add_argument("--regions", default=",".join("0x%X" % w for w in
                    range(0x18000, 0x20000, 0x800)))
    ap.add_argument("--out", default="work/gfx/p104/fill")
    a = ap.parse_args()

    fill = int(a.fill, 0) & 0xFFFF
    regions = [int(r, 0) for r in a.regions.split(",")]
    os.makedirs(a.out, exist_ok=True)

    core = mgba.core.load_path(a.rom)
    if core is None:
        raise SystemExit("mGBA could not load %s" % a.rom)
    fb = mgba.image.Image(*core.desired_video_dimensions())
    core.set_video_buffer(fb)
    core.reset()

    vram = core.memory.vram  # bus-backed view: raw ffi.buffer writes do NOT reach mgba's renderer (bitmap cache); bus writes do

    def shot():
        return fb.to_pil().convert("RGB")

    def run_to(target):
        nonlocal frame
        while frame < target:
            core.set_keys(raw=0)
            core.run_frame()
            frame += 1

    # Drive the route with its keys up to the frame just before --frame, then hold keys
    # off so the options screen is idle while we fill/shoot.
    frame = 0
    for span, keys in plan_of(a.route):
        if frame >= a.frame:
            break
        mask = 0
        for k in keys.split("|"):
            if k in KEYS:
                mask |= 1 << getattr(core, KEYS[k])
        for _ in range(span):
            if frame >= a.frame:
                break
            core.set_keys(raw=mask)
            core.run_frame()
            frame += 1
        core.set_keys(raw=0)
    run_to(a.frame)

    baseline = shot()
    baseline.save(os.path.join(a.out, "baseline.png"))
    print("baseline at f%d saved" % frame)

    # Control: run one idle frame, diff -> animation noise floor.
    core.set_keys(raw=0)
    core.run_frame()
    frame += 1
    idle = shot()
    floor = _diff_stats(baseline, idle)
    print("control (1 idle frame): %s" % floor)

    results = []
    for reg in regions:
        orig = [vram.u16[reg + i] for i in range(0, 0x800, 2)]
        # fill
        for i in range(0, 0x800, 2):
            vram.u16[reg + i] = fill
        core.set_keys(raw=0)
        core.run_frame()
        frame += 1
        filled = shot()
        # restore
        for i, val in enumerate(orig):
            vram.u16[reg + 2 * i] = val
        st = _diff_stats(baseline, filled)
        results.append((reg, st))
        tag = "CHANGED" if st["n"] > floor_n(floor) else "."
        print("region %05X: %s  delta=%d px  box=%s" %
              (reg, tag, st["n"], st["box"]))
        if st["n"] > floor_n(floor):
            filled.save(os.path.join(a.out, "fill_%05X.png" % reg))
            d = ImageChops.difference(baseline, filled)
            d.save(os.path.join(a.out, "diff_%05X.png" % reg))

    print("\n== ranked by delta ==")
    for reg, st in sorted(results, key=lambda t: -t[1]["n"]):
        print("  %05X  %6d px  box=%s" % (reg, st["n"], st["box"]))


def _diff_stats(a, b):
    d = ImageChops.difference(a, b).convert("L")
    bbox = d.getbbox()
    n = sum(1 for p in d.getdata() if p > 8)
    return {"n": n, "box": bbox}


def floor_n(floor):
    return max(4, floor["n"] // 2)


if __name__ == "__main__":
    main()