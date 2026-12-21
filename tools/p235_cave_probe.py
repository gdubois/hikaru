#!/usr/bin/env python3
"""p235_cave_probe.py - log record-hdr cave (0x08072900), trampoline
(0x080725B8) and normalizer helper (0x08072678) entries during a route.
Prints pc, r0, r1, word [r1], DFF8[0:20], B154[0:12] at each entry.
"""
import argparse
import sys

import _boot  # noqa: F401
from mgba_env import ensure_env  # noqa: E402
ensure_env()
import mgba.core  # noqa: E402
from mgba import log as _log  # noqa: E402

_log.silence()
from mgba_run import KEYS, plan_of  # noqa: E402

W = lambda a, n: bytes(core.memory.wram.u8[a - 0x02000000:a - 0x02000000 + n]).hex()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("--route", required=True)
    ap.add_argument("--sav")
    ap.add_argument("--step-from", type=int, default=5300)
    ap.add_argument("--stop-frame", type=int, default=5600)
    ap.add_argument("--max-steps", type=int, default=2000000)
    a = ap.parse_args()

    core = mgba.core.load_path(a.rom)
    if core is None:
        raise SystemExit(f"mGBA could not load {a.rom}")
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
    print("manual frame %d, core.frame_counter %d, stop %d" % (frame, core.frame_counter, a.stop_frame), flush=True)
    seen = set()
    for step in range(a.max_steps):
        core.step()
        pc = core.cpu.pc
        if core.frame_counter >= a.stop_frame:
            break
        if pc in (0x08072900, 0x080725B8, 0x08072678) and pc not in seen:
            seen.add(pc)
            g = core.cpu.gprs
            w1 = int.from_bytes(bytes(core.memory.wram.u8[g[1] - 0x02000000:g[1] - 0x02000000 + 4]), "little") \
                if 0x02000000 <= g[1] < 0x02040000 - 4 else -1
            print("HIT step=%d f=%d pc=%08X r0=%08X r1=%08X [r1]=%08X DFF8=%s B154=%s"
                  % (step, core.frame_counter, pc, g[0], g[1], w1,
                     W(0x0200DFF8, 20), W(0x0200B154, 12)), flush=True)


if __name__ == "__main__":
    main()
