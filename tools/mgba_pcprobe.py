#!/usr/bin/env python3
"""Name where a frozen scene spins: boot a ROM on a route, then print the CPU PC once
per frame (and a histogram over N frames). A PC set that repeats across frames names the
loop the game is stuck in; a healthy idle scene spins in the BIOS sleep instead.

Pass 144 used this on the parked 8-char keypad set: the freeze spins in the writer body
(0x0801AD74/76 ...) plus BIOS {0x1A8, 0x8}, while the untouched build idles at BIOS
0x1F8 - the spin location, not a hang inside one instruction.

    python3 tools/mgba_pcprobe.py ROM [--route R] [--frames N]

--route lines are "<frames> <keys>" like mgba_run.py; after the route the tracer steps
N idle frames (default 40) and prints state/pc per frame, then the PC histogram.
The mGBA bindings are Linux-only; run under WSL like the other mgba tools.
"""
from __future__ import annotations
import argparse
import collections
import os
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))

KEYS = ("a", "b", "select", "start", "right", "left", "up", "down", "l", "r")


def mask(core, keys):
    """Route key names ("a|start") -> mGBA key bitmask (KEY_* are bit indices)."""
    m = 0
    for key in keys.split("|"):
        if key != "-":
            if key not in KEYS:
                raise SystemExit("unknown key in route: %s" % key)
            m |= 1 << getattr(core, "KEY_" + key.upper())
    return m


def parse_route(path):
    """Route lines "<frames> <keys>" -> [(span, keys)], same grammar as mgba_run's
    plan_of: comment lines skipped, extra columns ignored. A malformed line raises."""
    plan = []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            parts = line.split()
            if len(parts) >= 2 and not line.startswith("#"):
                plan.append((int(parts[0]), parts[1]))
    return plan


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("rom")
    ap.add_argument("--route", default=os.path.join(TOOLS, "routes", "boot.txt"))
    ap.add_argument("--frames", type=int, default=40, help="idle frames to trace after the route")
    ap.add_argument("--hist", type=int, default=0, help="extra histogram frames (0 = none)")
    a = ap.parse_args(argv)

    # Lazy: importing the bindings re-execs the process (LD_PRELOAD shim), which would
    # kill a pytest session that only wants the pure helpers above.
    sys.path.insert(0, os.path.join(TOOLS, "shared", "tools"))
    from mgba_env import ensure_env
    ensure_env()
    from mgba import log as _log
    _log.silence()
    import mgba.core

    core = mgba.core.load_path(a.rom)
    core.reset()
    frame = 0
    for span, keys in parse_route(a.route):
        m = mask(core, keys)
        for _ in range(span):
            core.set_keys(raw=m)
            core.run_frame()
            frame += 1

    hist = collections.Counter()
    for _ in range(a.frames + a.hist):
        core.set_keys(raw=0)
        core.run_frame()
        frame += 1
        pc = core.cpu.pc
        hist[pc] += 1
        if not a.hist:
            print("f=%d pc=%s" % (frame, hex(pc)))
    for pc, n in hist.most_common(10):
        print("pc %s x%d" % (hex(pc), n))


if __name__ == "__main__":
    main()