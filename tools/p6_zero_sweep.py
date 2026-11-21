#!/usr/bin/env python3
"""Locate on-screen art by zeroing ROM windows and diffing a screenshot.

Usage: python3 -X utf8 tools/p6_zero_sweep.py <rom> <baseline.png> <x,y,w,h[,x,y,w,h...]>
       [--from 0x4e0000 --to 0x520000 --step 0x2000] [--state <mstate>]
       [--route-str "60 -;20 a;..."] [--frames 400] [--shot 350] [--out work/qa/sweep]

Writes a scratch ROM per window (zeros across the window), runs emu.py with the
same navigation as the baseline run, and reports how many pixels inside the
boxes changed. Zeroing a graphics window kills the art it draws; a code window
usually breaks the run instead.
"""
import argparse
import os
import shutil
import subprocess
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EMU = os.path.join(ROOT, ".agents/skills/translate-retro-game/scripts/emu.py")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("baseline")
    ap.add_argument("boxes", help="x,y,w,h[,x,y,w,h...]")
    ap.add_argument("--from", dest="frm", type=lambda x: int(x, 0), default=0x4E0000)
    ap.add_argument("--to", dest="to", type=lambda x: int(x, 0), default=0x520000)
    ap.add_argument("--step", type=lambda x: int(x, 0), default=0x2000)
    ap.add_argument("--state")
    ap.add_argument("--route-str")
    ap.add_argument("--frames", type=int, default=400)
    ap.add_argument("--shot", type=int, default=350)
    ap.add_argument("--out", default="work/qa/zero_sweep")
    a = ap.parse_args()

    env = dict(os.environ, DOTNET_ROOT=os.path.join(ROOT, "tools/dotnet"))
    base = Image.open(a.baseline).convert("RGB")
    boxes = [int(v) for v in a.boxes.split(",")]
    pts = [(x + dx, y + dy) for x, y, w, h in zip(*[iter(boxes)] * 4)
           for dx in range(w) for dy in range(h)]
    rom = bytearray(open(a.rom, "rb").read())
    scratch = os.path.join(ROOT, "work/gfx/sweep_tmp.gba")
    out = os.path.join(ROOT, a.out)
    for off in range(a.frm, a.to, a.step):
        img = bytearray(rom)
        img[off:off + a.step] = bytes(a.step)
        open(scratch, "wb").write(img)
        shutil.rmtree(out, ignore_errors=True)
        cmd = [sys.executable, EMU, scratch, "--out", out, "--frames", str(a.frames),
               "--shots", str(a.shot)]
        if a.state:
            cmd += ["--state-in", a.state]
        if a.route_str:
            cmd += ["--route-str", a.route_str]
        subprocess.run(cmd, env=env, check=True, capture_output=True)
        png = os.path.join(out, "f%06d.png" % a.shot)
        if not os.path.exists(png):
            print(hex(off), "NO SHOT (run failed?)")
            continue
        im = Image.open(png).convert("RGB")
        ch = [p for p in pts if im.getpixel(p) != base.getpixel(p)]
        if ch:
            xs = [p[0] for p in ch]; ys = [p[1] for p in ch]
            print(hex(off), "changed", len(ch), "/", len(pts), "bbox",
                  min(xs), min(ys), max(xs), max(ys), flush=True)
        else:
            print(hex(off), "changed 0 /", len(pts), flush=True)


if __name__ == "__main__":
    main()
