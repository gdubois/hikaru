#!/usr/bin/env python3
"""Trace bl 0x8025084 (placement) calls in f5327: args + record fields.
Usage: probe_place.py ROM --route R --frame F
"""
import argparse
import os
import struct
import _boot  # noqa: F401
from mgba_env import ensure_env  # noqa: E402
ensure_env()
import mgba.core  # noqa: E402
import mgba.log as log  # noqa: E402
log.silence()
from mgba_run import KEYS, plan_of  # noqa: E402


def u32(mem, addr):
    return struct.unpack_from("<I", mem, addr)[0]


def main():
    a = argparse.ArgumentParser()
    a.add_argument("rom")
    a.add_argument("--route", required=True)
    a.add_argument("--frame", type=int, default=5327)
    args = a.parse_args()

    core = mgba.core.load_path(args.rom)
    if core is None:
        raise SystemExit("mGBA could not load %s" % args.rom)
    core.reset()
    for span, keys in plan_of(args.route):
        mask = 0
        for k in keys.split("|"):
            if k in KEYS:
                mask |= 1 << getattr(core, KEYS[k])
        for _ in range(span):
            if core.frame_counter > args.frame:
                return
            core.set_keys(raw=mask)
            fr_before = core.frame_counter
            if fr_before != args.frame:
                core.run_frame()
                continue
            rom = bytes(core.memory.rom.u8) if hasattr(core.memory, "rom") else None
            while core.frame_counter == fr_before:
                pc = core.cpu.gprs[15] & ~1
                core.step()
                if pc == 0x08028018 or pc == 0x08028034 or pc == 0x080280E2:
                    pass
                # detect bl 0x8025084 by lr after step
                if (core.cpu.gprs[15] & ~1) in (0x08025084, 0x08005084):
                    g = core.cpu.gprs
                    print("PLACE f=%d r0=%08X r1=%d r2=%d r3=%08X lr=%08X"
                          % (fr_before, g[0], g[1], g[2], g[3], g[14]), flush=True)
        core.set_keys(raw=0)
    print("done")


if __name__ == "__main__":
    main()
