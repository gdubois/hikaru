#!/usr/bin/env python3
"""pctrace.py - print every pc in a step window around the f5398 compose."""
import argparse, sys
import _boot  # noqa: F401
from mgba_env import ensure_env  # noqa: E402
ensure_env()
import mgba.core  # noqa: E402
from mgba import log as _log  # noqa: E402
_log.silence()
from mgba_run import KEYS, plan_of  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("rom")
ap.add_argument("--route", required=True)
ap.add_argument("--step-from", type=int, required=True)
ap.add_argument("--lo", type=int, required=True)
ap.add_argument("--hi", type=int, required=True)
ap.add_argument("--sav")
ap.add_argument("--keys", default="")
a = ap.parse_args()

core = mgba.core.load_path(a.rom)
if core is None:
    raise SystemExit("load failed")
core.reset()
if a.sav:
    sram = core.memory.sram
    for i, b in enumerate(open(a.sav, "rb").read()):
        sram.u8[i] = b
frame = 0
for span, keys in plan_of(a.route):
    if frame >= a.step_from:
        break
    mask = 0
    for k in keys.split("|"):
        if k in KEYS:
            mask |= 1 << getattr(core, KEYS[k])
    for _ in range(span):
        if frame >= a.step_from:
            break
        core.set_keys(raw=mask)
        core.run_frame()
        frame += 1
    core.set_keys(raw=0)
if a.keys:
    mask = 0
    for k in a.keys.split("|"):
        if k in KEYS:
            mask |= 1 << getattr(core, KEYS[k])
    core.set_keys(raw=mask)
print("stepping from frame %d" % frame, flush=True)
for step in range(a.hi + 1):
    core.step()
    pc = core.cpu.pc
    if a.lo <= step <= a.hi or (0x08025300 <= pc < 0x08025400 or 0x080725B0 <= pc < 0x08072700
            or 0x08028420 <= pc < 0x08028430 or 0x08072900 <= pc < 0x08072940):
        print("step=%d f=%d pc=%08X lr=%08X r0=%08X r1=%08X r3=%08X" %
              (step, core.frame_counter, pc, core.cpu.gprs[14],
               core.cpu.gprs[0], core.cpu.gprs[1], core.cpu.gprs[3]), flush=True)
