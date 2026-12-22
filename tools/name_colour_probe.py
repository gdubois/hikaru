#!/usr/bin/env python3
"""Probe which name-colour cave fires on a route (pass 245).

The three caves (expander 0x0809FF6C, renderer 0x0809FF80, draw-loop
0x0809FFB0) are invisible to run_frame(). This tool builds a scratch-only
instrumented ROM: trampoline stubs in free cave space (0x0809FFD4+) record
the cave id (1/2/3) in WRAM 0x0203FFFC, then branch to the real cave, and
the hook sites are re-pointed at the stubs. The real build is untouched.

    python3 tools/name_colour_probe.py scan ROUTE [--sav SAV]
        first-hit frame per cave over the route, at run_frame speed
    python3 tools/name_colour_probe.py shot ROUTE [--sav SAV] [--want 2] --out DIR
        screenshot the first frame cave WANT (default 2) fires

Scan of all 36 vision-gate routes (pass 245): expander fires on story
routes, renderer on repro_dialog/match_values/kifu_saved, draw-loop never.
"""
import argparse
import os
import sys

import _boot  # noqa: F401
from mgba_env import ensure_env  # noqa: E402
ensure_env()

STUBS = [(0x0809FFD4, 1, 0x0809FF6C, 0x08026E32),
         (0x0809FFF4, 2, 0x0809FF80, 0x08027764),
         (0x080A0014, 3, 0x0809FFB0, 0x08027FD6)]
FLAG = 0x3FFFC
INSTR = "work/qa/name_caves/instr.gba"


def build_instrumented():
    from keystone import Ks, KS_ARCH_ARM, KS_MODE_THUMB
    ks = Ks(KS_ARCH_ARM, KS_MODE_THUMB)
    rom = bytearray(open("build/Hikaru no Go (English).gba", "rb").read())
    for addr, cid, cave, site in STUBS:
        enc, _ = ks.asm("""
push {r0, r1, r2}
ldr r1, =0x0203fffc
ldr r2, =%d
str r2, [r1]
pop {r0, r1, r2}
b 0x%08x
""" % (cid, cave), addr=addr)
        assert len(enc) <= 0x20, (hex(addr), len(enc))
        rom[addr - 0x08000000:addr - 0x08000000 + len(enc)] = bytes(enc)
        bl, _ = ks.asm("bl 0x%08x" % addr, addr=site)
        rom[site - 0x08000000:site - 0x08000000 + 4] = bytes(bl)
    os.makedirs(os.path.dirname(INSTR), exist_ok=True)
    open(INSTR, "wb").write(rom)
    return INSTR


def _load(route, sav, video=False):
    import mgba.core
    from mgba import log as _log
    _log.silence()
    from mgba_run import KEYS, plan_of
    core = mgba.core.load_path(INSTR)
    fb = None
    if video:
        import mgba.image
        fb = mgba.image.Image(*core.desired_video_dimensions())
        core.set_video_buffer(fb)
    core.reset()
    if sav:
        sram = core.memory.sram
        for i, b in enumerate(open(sav, "rb").read()):
            sram.u8[i] = b
    return core, fb, KEYS, plan_of(route)


def _run(core, plan, keys, want=None, fb=None, out=None):
    frame = 0
    for span, keystr in plan:
        mask = 0
        for k in keystr.split("|"):
            if k in keys:
                mask |= 1 << getattr(core, keys[k])
        core.set_keys(raw=mask)
        for _ in range(span):
            core.run_frame()
            frame += 1
            if want is None:
                v = core.memory.wram.u8[FLAG]
                if v:
                    core.memory.wram.u8[FLAG] = 0
                    yield frame, v
            elif core.memory.wram.u8[FLAG] == want:
                core.memory.wram.u8[FLAG] = 0
                path = os.path.join(out, "cave%d_f%06d.png" % (want, frame))
                fb.to_pil().convert("RGB").save(path)
                return path
        core.set_keys(raw=0)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["scan", "shot"])
    ap.add_argument("route")
    ap.add_argument("--sav")
    ap.add_argument("--want", type=int, default=2)
    ap.add_argument("--out", default="work/qa/name_caves/probe")
    a = ap.parse_args()
    build_instrumented()
    if a.mode == "scan":
        core, _, keys, plan = _load(a.route, a.sav)
        first = {}
        for frame, cid in _run(core, plan, keys):
            first.setdefault(cid, frame)
        print(a.route, "cave first-hits:", first)
    else:
        core, fb, keys, plan = _load(a.route, a.sav, video=True)
        os.makedirs(a.out, exist_ok=True)
        print(_run(core, plan, keys, want=a.want, fb=fb, out=a.out) or "no hit")


if __name__ == "__main__":
    main()
