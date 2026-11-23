#!/usr/bin/env python3
"""Tile-granular zero sweep: which screen 8x8 cells does each ROM tile paint?

    python3 tools/p16_roomtiles.py ROM --route R --shot F [--from 0x5C5640 --to 0x5CD380
        --step 0x40 --out work/gfx/p16/room_tiles.tsv]

One cold boot per window (the hub route costs ~2 s), so a 501-tile container sweep is
~17 min. Output: TSV of offset, tile index, changed-pixel count, and the changed
screen cells as x,y pairs (8 px grid), plus a run-line per window on stdout.
"""
from __future__ import annotations

import argparse
import os
import sys

import numpy as np
from PIL import Image, ImageChops

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mgba_run import Session, plan_of  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("--route", required=True)
    ap.add_argument("--shot", type=int, required=True)
    ap.add_argument("--frames", type=int)
    ap.add_argument("--from", dest="frm", type=lambda x: int(x, 0), default=0)
    ap.add_argument("--to", dest="to", type=lambda x: int(x, 0), required=True)
    ap.add_argument("--step", type=lambda x: int(x, 0), default=0x40)
    ap.add_argument("--fill", type=lambda x: int(x, 0), default=0)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    rom = bytearray(open(args.rom, "rb").read())
    plan = plan_of(args.route)
    os.makedirs("work/gfx", exist_ok=True)
    tmp = f"work/gfx/roomtiles_tmp_{os.getpid()}.gba"
    with open(tmp, "wb") as handle:
        handle.write(rom)
    base = shot(tmp, plan, args.shot, args.frames)
    base_np = np.asarray(base)
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    try:
        with open(args.out, "w") as out:
            out.write("offset\tindex\tpixels\tcells\n")
            for off in range(args.frm, args.to, args.step):
                patched = bytearray(rom)
                patched[off:off + args.step] = bytes([args.fill]) * args.step
                with open(tmp, "wb") as handle:
                    handle.write(patched)
                try:
                    img = shot(tmp, plan, args.shot, args.frames)
                except RuntimeError:
                    print(f"0x{off:06X} LOAD FAILED", flush=True)
                    continue
                diff = (base_np != np.asarray(img)).any(axis=2)
                n = int(diff.sum())
                cells = [f"{x},{y}" for y in range(0, 160, 8) for x in range(0, 240, 8)
                         if diff[y:y + 8, x:x + 8].any()]
                print(f"0x{off:06X} {n:5d} px  {len(cells)} cells", flush=True)
                out.write(f"0x{off:06X}\t{(off-args.frm)//args.step}\t{n}\t"
                          f"{' '.join(cells)}\n")
                out.flush()
    finally:
        os.remove(tmp)
    return 0


def shot(rom: str, plan: list[tuple[int, str]], frame: int,
         stop: int | None = None) -> Image.Image:
    """Cold-boot ROM and return the screenshot at FRAME, capped at STOP frames."""
    return next(Session(rom, plan).run([frame], stop=stop)).image


if __name__ == "__main__":
    sys.exit(main())
