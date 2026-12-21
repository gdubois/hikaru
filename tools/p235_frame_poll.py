#!/usr/bin/env python3
"""p235_frame_poll.py - run a route frame-by-frame, printing every frame
where WRAM 0x0200DFF8[0:20] or 0x0200B154[0:12] changes."""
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
    ap.add_argument("--sav")
    ap.add_argument("--stop-frame", type=int, default=5650)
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
    prev = None
    for span, keys in plan_of(a.route):
        mask = 0
        for k in keys.split("|"):
            if k in KEYS:
                mask |= 1 << getattr(core, KEYS[k])
        for _ in range(span):
            if frame >= a.stop_frame:
                break
            core.set_keys(raw=mask)
            core.run_frame()
            frame += 1
            w = core.memory.wram.u8
            cur = (bytes(w[0xDFF8:0xDFF8 + 20]), bytes(w[0xB154:0xB154 + 12]))
            if cur != prev:
                print("f=%d DFF8=%s B154=%s" % (
                    frame, cur[0].hex(" "), cur[1].hex(" ")), flush=True)
                prev = cur
        core.set_keys(raw=0)


if __name__ == "__main__":
    main()
