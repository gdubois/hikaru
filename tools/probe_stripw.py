#!/usr/bin/env python3
"""Step-trace: log pc whenever strip 0x03007ABC..+0x180 bytes change.
Usage: probe_stripw.py ROM --route R --start F --stop F
"""
import argparse
import _boot  # noqa: F401
from mgba_env import ensure_env  # noqa: E402
ensure_env()
import mgba.core  # noqa: E402
import mgba.log as log  # noqa: E402
log.silence()
from mgba_run import KEYS, plan_of  # noqa: E402

BASE = 0x03007ABC
SPAN = 0x180


def main():
    a = argparse.ArgumentParser()
    a.add_argument("rom")
    a.add_argument("--route", required=True)
    a.add_argument("--start", type=int, default=5327)
    a.add_argument("--stop", type=int, default=5328)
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
            if core.frame_counter > args.stop:
                return
            core.set_keys(raw=mask)
            fr_before = core.frame_counter
            if fr_before < args.start or fr_before > args.stop:
                core.run_frame()
                continue
            iw = core.memory.iwram.u8
            OFF = BASE - 0x03000000
            prev = bytes(iw[OFF:OFF + SPAN])
            while core.frame_counter == fr_before:
                pc = core.cpu.gprs[15] & ~1
                core.step()
                cur = bytes(iw[OFF:OFF + SPAN])
                if cur != prev:
                    diffs = [hex(BASE + i) for i in range(SPAN) if cur[i] != prev[i]]
                    print("f=%d pc=%08X wrote %s (n=%d)" % (fr_before, pc, diffs[:10], len(diffs)), flush=True)
                    prev = cur
        core.set_keys(raw=0)
    print("done")


if __name__ == "__main__":
    main()
