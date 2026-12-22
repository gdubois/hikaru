#!/usr/bin/env python3
"""packhunt.py - step a route from --step-from, log every 0x0800503E (pack
renderer wrapper) entry: frame, r0 (struct), r1 (data: descriptor or glyph
pack), r2, lr. Finds every pop-up glyph pack an option cycle renders.

  LD_PRELOAD=$PWD/tools/mgba-build/mgba-shim.so python3 tools/packhunt.py \
      "rom/Hikaru no Go (Japan).gba" --route tools/routes/beg_all.txt \
      --step-from 13000 --out work/gfx/p241/packs.log
"""
import argparse

import _boot  # noqa: F401
from mgba_env import ensure_env  # noqa: E402
ensure_env()
from mgba import log as _log  # noqa: E402
import mgba.core  # noqa: E402
from mgba_run import KEYS, plan_of  # noqa: E402
_log.silence()

WANT = 0x0800503E


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("--route", required=True)
    ap.add_argument("--step-from", type=int, default=13000)
    ap.add_argument("--out", default="-")
    ap.add_argument("--sav")
    a = ap.parse_args()
    core = mgba.core.load_path(a.rom)
    if core is None:
        raise SystemExit("load failed")
    core.reset()
    if a.sav:
        import os
        sram = core.memory.sram
        for i, b in enumerate(open(a.sav, "rb").read()):
            sram.u8[i] = b
    out = open(a.out, "w") if a.out != "-" else None
    frame = 0
    for span, keys in plan_of(a.route):
        mask = 0
        for k in keys.split("|"):
            if k in KEYS:
                mask |= 1 << getattr(core, KEYS[k])
        if frame + span <= a.step_from:
            core.set_keys(raw=mask)
            for _ in range(span):
                core.run_frame()
            frame += span
            core.set_keys(raw=0)
            continue
        core.set_keys(raw=mask)
        target = frame + span
        while core.frame_counter < target:
            core.step()
            if core.cpu.pc == WANT:
                g = core.cpu.gprs
                line = ("f=%d r0=%08X r1=%08X r2=%08X lr=%08X"
                        % (core.frame_counter, g[0], g[1], g[2], g[14]))
                print(line, flush=True)
                if out:
                    out.write(line + "\n")
                    out.flush()
        frame = target
        core.set_keys(raw=0)
    if out:
        out.close()
    print("done at frame", frame)


if __name__ == "__main__":
    main()
