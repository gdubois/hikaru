#!/usr/bin/env python3
"""Run the GBA in mGBA's Python core and dump memory — fast enough for RE tracing.

Mesen's Lua address hooks crawl at ~15 KB of watched range; this core runs a
whole route in ~2 s and lets Python read RAM/ROM directly.

    python3 tools/mgba_run.py ROM --frames 5301 --route tools/routes/options.txt \
        --probe 2000,4700,4900 --dump wram=work/ram.bin --dump vram=work/vram.bin

--route lines are "<frames> <keys>", keys = "-" (none) or "a|b|start|right|...".
The boot/step/capture machinery is tools/session.py's Session - route -> per-step
frames, state -> warp, and the ONE per-step capture hook (on_step) this CLI rides
for --poke/--findram/--ramdump/--probe/--shot/--find. This file stays the re-export
seam the route-driven probes import from (Session, plan_of, KEYS, run_route,
region_bytes, Frame, ffi, mgba); `import mgba_env` above the bindings preloads
tools/mgba-build/mgba-shim.so (stubs for the eReader symbols libmgba drops when it
is built without PNG); the import re-execs the script once.
"""
from __future__ import annotations
import argparse
import os
import sys

import _boot  # noqa: F401
from mgba_env import ensure_env, parse_pokes, poke  # noqa: E402  (the shared boot seam + poke grammar)
ensure_env()  # sys.path + the LD_PRELOAD re-exec; must precede the bindings
from mgba import log as _log  # noqa: E402
import mgba.image  # noqa: E402

import mgba.core  # noqa: E402

from PIL import Image

_log.silence()  # the HLE BIOS logs one line per SWI; 8000 lines per run
from mgba._pylib import ffi  # noqa: E402
from session import Session, capture_shot, plan_of  # noqa: E402
from session import Frame, KEYS, region_bytes, run_route, shot_path  # noqa: E402,F401  (re-export seam)

# DISPCNT, BGCNT0-3, BGxOFS(4), WIN0H, WIN0V, WININ, MOSAIC, BLDCNT, BLDALPHA,
# KEYINPUT (active low)
REGS = [0x00, 0x08, 0x0A, 0x0C, 0x0E, 0x10, 0x12, 0x14, 0x16, 0x18, 0x1A, 0x1C, 0x1E,
        0x40, 0x42, 0x44, 0x4C, 0x50, 0x52, 0x130]


def ppu(core, frame):
    """Print the PPU registers at FRAME (DISPCNT, BGCNTs, windows, blend, keys)."""
    io = core.memory.io.u16
    print(f"f={frame:<5} " + " ".join(f"{r:02X}:{io[r]:04X}" for r in REGS))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("--frames", type=int, required=True)
    ap.add_argument("--route")
    ap.add_argument("--probe", help="comma list of frames at which to print PPU regs")
    ap.add_argument("--find", help="stop when ROM bytes OFF:LEN (default 64) appear in VRAM")
    ap.add_argument("--dump", action="append", default=[],
                    help="REGION[:start:len]=out.bin (wram/iwram/vram/vramfull/palette/"
                    "oam/rom; vramfull = 0x20000 bytes with the BG maps at 0x18000+)")
    ap.add_argument("--shot", help="comma list of frames at which to write a PNG")
    ap.add_argument("--shot-out", default="work/qa/mgba")
    ap.add_argument("--poke", action="append", default=[],
                    help="FRAME:ADDR:VAL write a u32 into EWRAM/IWRAM at that frame")
    ap.add_argument("--findram", action="append", default=[],
                    help="FRAME:VAL print EWRAM/IWRAM addresses holding that u32")
    ap.add_argument("--ramdump", action="append", default=[],
                    help="FRAME:REGION=out.bin write a RAM region at that frame")
    ap.add_argument("--sav", help="SRAM save file: loaded before the run, written back after")
    ap.add_argument("--state", help="raw state file (from --save-state): warp into it at f=0")
    ap.add_argument("--save-state", help="write the raw state stream at the end of the run")
    a = ap.parse_args()

    # STATE rides along: run() resets (it binds the software renderer when shots exist)
    # and then warps into STATE itself - the CLI's validating load above is wiped by that
    # reset, so a shot run with --state used to replay boot instead of the frozen frame.
    sess = Session(a.rom, [], a.state)  # the plan lands below, where the route file was read before
    core = sess.core
    core.reset()
    if a.sav and os.path.exists(a.sav):
        # cold runs start with blank SRAM, so rank points/wins reset every run;
        # this carries them over so a rank-up can be reached without a real session
        sram = core.memory.sram
        for i, b in enumerate(open(a.sav, "rb").read()):
            sram.u8[i] = b
        print("loaded %s into SRAM (%d bytes)" % (a.sav, i + 1))
    print("title:", core.game_title, "| logo word:",
          "%08X" % core.memory.rom.u32[0xC0])

    sig = None
    if a.find:
        parts = [int(x, 0) for x in a.find.split(":")]
        rom = open(a.rom, "rb").read()
        off = parts[0]
        while not any(rom[off:off + 32]):
            off += 1
        sig = rom[off:off + (parts[1] if len(parts) > 1 else 64)]
    vbuf = ffi.buffer(core._native.video.vram, 0x18000)

    plan = plan_of(a.route) if a.route else []
    sess.plan = plan
    probes = {int(x, 0) for x in a.probe.split(",")} if a.probe else set()
    shots = {int(x, 0) for x in a.shot.split(",")} if a.shot else set()
    if shots:
        os.makedirs(a.shot_out, exist_ok=True)

    if a.state:
        # validate + print where the CLI has always done it; run() warps again after its
        # own reset (the CLI's order: reset, then the state load), same bytes, same RAM
        if not core.load_raw_state(open(a.state, "rb").read()):
            sys.exit(f"{a.state} is not an mGBA state for this ROM")
        print("loaded state %s (frames count from here)" % a.state)

    pokes, finds = {}, {}
    for fr, addr, val, w in parse_pokes(a.poke):
        pokes.setdefault(fr, []).append((addr, val, w))
    for spec in a.findram:
        fr, val = (int(x, 0) for x in spec.split(":"))
        finds.setdefault(fr, []).append(val & 0xFFFFFFFF)
    dumps = {}
    for spec in a.ramdump:
        fr, rest = spec.split(":", 1)
        region, out = rest.split("=", 1)
        dumps.setdefault(int(fr, 0), []).append((region, out))

    ran = [0]
    hit = None

    def step(frame):
        """The per-step hook run() drives: pokes, RAM finds, dumps, PPU probes, --find."""
        nonlocal hit
        ran[0] = frame
        if frame in pokes:
            for addr, val, w in pokes[frame]:
                poke(core, addr, val, w)
        if frame in finds:
            for val in finds[frame]:
                for base, name in ((0x02000000, "wram"), (0x03000000, "iwram")):
                    buf = region_bytes(core, name)
                    at = [base + i for i in range(0, len(buf) - 3, 4)
                          if int.from_bytes(buf[i:i + 4], "little") == val]
                    print(f"f={frame} RAM {val:#x} in {name}: "
                          + " ".join(f"{x:08X}" for x in at[:24])
                          + (f" (+{len(at) - 24} more)" if len(at) > 24 else ""))
        if frame in dumps:
            for region, out in dumps[frame]:
                os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
                open(out, "wb").write(region_bytes(core, region))
                print("ramdump f=%d %s -> %s" % (frame, region, out))
        if frame in probes:
            ppu(core, frame)
        if sig and sig in vbuf[:]:
            hit = frame
            return True
        return None

    for frame in sess.run(shots, on_step=step, stop=a.frames, fill=True):
        p = capture_shot(frame.image, a.rom, frame.number, a.shot_out)
        print("shot f=%d -> %s" % (frame.number, p))
    print("ran", ran[0], "frames", ("| VRAM signature hit at f=%d" % hit) if hit else "| no signature hit")
    if a.save_state:
        os.makedirs(os.path.dirname(a.save_state) or ".", exist_ok=True)
        sess.save_state(a.save_state)
        print("wrote state -> %s" % a.save_state)
    if a.sav:
        os.makedirs(os.path.dirname(a.sav) or ".", exist_ok=True)
        open(a.sav, "wb").write(region_bytes(core, "sram"))
        print("wrote SRAM -> %s" % a.sav)

    for spec in a.dump:
        where, out = spec.split("=")
        parts = where.split(":")
        buf = region_bytes(core, parts[0])
        start = int(parts[1], 0) if len(parts) > 1 else 0
        size = int(parts[2], 0) if len(parts) > 2 else len(buf) - start
        data = buf[start:start + size]
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        open(out, "wb").write(data)
        print("dumped %s (%d bytes) -> %s" % (where, size, out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
