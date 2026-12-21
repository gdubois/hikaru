#!/usr/bin/env python3
"""Minimal probe: first hits of pc 0x0809FF20 (width cave) and
0x08022946 (its call site), with r0 and frame. Usage:
python3 -X utf8 tools/probe_cave.py ROM --route R --max-frames N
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
    ap.add_argument("--watch", default="0809FF20,0809FF22,0809FF40,08022946")
    a = ap.parse_args()
    watch = {int(x, 16) for x in a.watch.split(",")}
    core = mgba.core.load_path(a.rom)
    if core is None:
        raise SystemExit("mGBA could not load %s" % a.rom)
    core.reset()
    hits = 0
    for span, keys in plan_of(a.route):
        mask = 0
        for k in keys.split("|"):
            if k in KEYS:
                mask |= 1 << getattr(core, KEYS[k])
        for _ in range(span):
            if core.frame_counter >= a.max_frames:
                print("done (frame cap)")
                return
            core.set_keys(raw=mask)
            fr_before = core.frame_counter
            # step one frame instruction by instruction
            while core.frame_counter == fr_before:
                core.step()
                pc = core.cpu.pc & ~1
                if pc in watch:
                    g = core.cpu.gprs
                    print("HIT pc=%08X f=%d r0=%08X r4=%08X r5=%08X lr=%08X"
                          % (pc, core.frame_counter, g[0], g[4], g[5], g[14]), flush=True)
                    hits += 1
                    if hits >= 20:
                        print("hit cap")
                        return
        core.set_keys(raw=0)
    print("done, hits=%d" % hits)


if __name__ == "__main__":
    main()
