#!/usr/bin/env python3
"""Probe: at pc==0x08028052 (DRAW), dump strip sp+0x204 (0x180 bytes),
r0/r1/r2. Usage: probe_draw.py ROM --route R --max-frames N
"""
import argparse

import _boot  # noqa: F401
from mgba_env import ensure_env  # noqa: E402
ensure_env()
import mgba.core  # noqa: E402
from mgba import log as _log  # noqa: E402

_log.silence()
from mgba_run import KEYS, plan_of  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("--route", required=True)
    ap.add_argument("--max-frames", type=int, default=6200)
    ap.add_argument("--count", type=int, default=6)
    a = ap.parse_args()
    core = mgba.core.load_path(a.rom)
    if core is None:
        raise SystemExit("mGBA could not load %s" % a.rom)
    core.reset()
    n = 0
    for span, keys in plan_of(a.route):
        mask = 0
        for k in keys.split("|"):
            if k in KEYS:
                mask |= 1 << getattr(core, KEYS[k])
        for _ in range(span):
            if core.frame_counter >= a.max_frames:
                return
            core.set_keys(raw=mask)
            fr_before = core.frame_counter
            while core.frame_counter == fr_before:
                core.step()
                if core.cpu.pc & ~1 == 0x08028052:
                    g = core.cpu.gprs
                    sp = g[13]
                    base = sp + 0x204
                    iw = bytes(core.memory.iwram.u8)
                    strip = iw[base - 0x03000000: base - 0x03000000 + 0x180]
                    print("DRAW f=%d r0=%08X first=%d last=%d sp=%08X"
                          % (core.frame_counter, g[0], g[1], g[2], sp), flush=True)
                    print("STRIP", strip.hex(), flush=True)
                    w = bytes(core.memory.wram.u8)
                    print("DESC 02005558:", w[0x558:0x5E0].hex(), flush=True)
                    n += 1
                    if n >= a.count:
                        return
        core.set_keys(raw=0)
    print("done n=%d" % n)


if __name__ == "__main__":
    main()
