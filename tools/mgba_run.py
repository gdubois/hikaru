#!/usr/bin/env python3
"""Run the GBA in mGBA's Python core and dump memory — fast enough for RE tracing.

Mesen's Lua address hooks crawl at ~15 KB of watched range; this core runs a
whole route in ~2 s and lets Python read RAM/ROM directly.

    python3 tools/mgba_run.py ROM --frames 5301 --route tools/routes/options.txt \
        --probe 2000,4700,4900 --dump wram=work/ram.bin --dump vram=work/vram.bin

--route lines are "<frames> <keys>", keys = "-" (none) or "a|b|start|right|...".
Set LD_PRELOAD to tools/mgba-build/mgba-shim.so (stubs for the eReader symbols
libmgba drops when it is built without PNG).
"""
import argparse
import glob
import os
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(TOOLS, "mgba-build")
for _p in glob.glob(os.path.join(BUILD, "python", "lib.*")):
    sys.path.insert(0, _p)

from mgba import log as _log  # noqa: E402
import mgba.image  # noqa: E402

import mgba.core  # noqa: E402

_log.silence()  # the HLE BIOS logs one line per SWI; 8000 lines per run
from mgba._pylib import ffi  # noqa: E402
KEYS = {
    "a": "KEY_A", "b": "KEY_B", "select": "KEY_SELECT", "start": "KEY_START",
    "right": "KEY_RIGHT", "left": "KEY_LEFT", "up": "KEY_UP", "down": "KEY_DOWN",
    "l": "KEY_L", "r": "KEY_R",
}

# DISPCNT, BGCNT0-3, BGxOFS(4), WIN0H, WIN0V, WININ, MOSAIC, BLDCNT, BLDALPHA,
# KEYINPUT (active low)
REGS = [0x00, 0x08, 0x0A, 0x0C, 0x0E, 0x10, 0x12, 0x14, 0x16, 0x18, 0x1A, 0x1C, 0x1E,
        0x40, 0x42, 0x44, 0x4C, 0x50, 0x52, 0x130]


def ppu(core, frame):
    io = core.memory.io.u16
    print("f=%-5d " % frame + " ".join("%02X:%04X" % (r, io[r]) for r in REGS))


def plan_of(path):
    """Route lines "<frames> <keys>" -> [(span, keys)]."""
    out = []
    for line in open(path):
        parts = line.split()
        if len(parts) >= 2 and not line.startswith("#"):
            out.append((int(parts[0]), parts[1]))
    return out


def capture(rom, frames, plan, shot):
    """Cold-boot ROM, run PLAN, return frame SHOT as a PIL RGB image."""
    core = mgba.core.load_path(rom)
    if core is None:
        raise RuntimeError("mGBA could not load %s" % rom)
    fb = mgba.image.Image(*core.desired_video_dimensions())
    core.set_video_buffer(fb)
    core.reset()  # the software renderer binds to the core at reset
    n = 0
    for span, keys in plan:
        mask = 0
        for k in keys.split("|"):
            if k in KEYS:
                mask |= 1 << getattr(core, KEYS[k])  # KEY_* are bit indices
        for _ in range(min(span, frames - n)):
            core.set_keys(raw=mask)
            core.run_frame()
            n += 1
            if n == shot:
                break
        core.set_keys(raw=0)
        if n >= shot:
            break
    return fb.to_pil().convert("RGB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("--frames", type=int, required=True)
    ap.add_argument("--route")
    ap.add_argument("--probe", help="comma list of frames at which to print PPU regs")
    ap.add_argument("--find", help="stop when ROM bytes OFF:LEN (default 64) appear in VRAM")
    ap.add_argument("--dump", action="append", default=[],
                    help="REGION[:start:len]=out.bin (wram/iwram/vram/palette/oam/rom)")
    ap.add_argument("--shot", help="comma list of frames at which to write a PNG")
    ap.add_argument("--shot-out", default="work/qa/mgba")
    a = ap.parse_args()

    core = mgba.core.load_path(a.rom)
    core.reset()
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
    probes = {int(x, 0) for x in a.probe.split(",")} if a.probe else set()
    shots = {int(x, 0) for x in a.shot.split(",")} if a.shot else set()
    fb = None
    if shots:
        fb = mgba.image.Image(*core.desired_video_dimensions())
        core.set_video_buffer(fb)
        core.reset()  # the software renderer is bound to the core at reset
        os.makedirs(a.shot_out, exist_ok=True)


    frame, hit = 0, None

    def step(mask):
        nonlocal frame, hit
        core.set_keys(raw=mask)
        core.run_frame()
        frame += 1
        if frame in probes:
            ppu(core, frame)
        if frame in shots:
            p = os.path.join(a.shot_out, "f%06d.png" % frame)
            fb.to_pil().convert("RGB").save(p)
            print("shot f=%d -> %s" % (frame, p))
        if sig and sig in vbuf[:]:
            hit = frame

    for span, key in plan:
        if frame >= a.frames or hit:
            break
        mask = 0
        for k in key.split("|"):
            if k in KEYS:
                # mGBA's KEY_* are bit indices, not masks: shift before OR-ing
                mask |= 1 << getattr(core, KEYS[k])
        span = min(span, a.frames - frame)
        for _ in range(span):
            step(mask)
        core.set_keys(raw=0)
    while frame < a.frames and not hit:
        step(0)
    print("ran", frame, "frames", ("| VRAM signature hit at f=%d" % hit) if hit else "| no signature hit")

    for spec in a.dump:
        where, out = spec.split("=")
        parts = where.split(":")
        region = getattr(core.memory, parts[0])
        start = int(parts[1], 0) if len(parts) > 1 else 0
        size = int(parts[2], 0) if len(parts) > 2 else region.size - start
        data = bytes(bytearray(region.u8[start:start + size]))
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        open(out, "wb").write(data)
        print("dumped %s (%d bytes) -> %s" % (where, size, out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
