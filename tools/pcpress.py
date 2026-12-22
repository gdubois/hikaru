#!/usr/bin/env python3
"""Press L for 20 frames, release, then single-step watching a VRAM window.

Catches the pop-up DMA: log step, frame, pc, lr, regs and DMA registers
when the window changes. The pop-up fires on the release edge (vramwatch
holding keys never saw it).
"""
import argparse

import _boot  # noqa: F401
from mgba_env import ensure_env  # noqa: E402
ensure_env()
from mgba import log as _log  # noqa: E402
import mgba.core  # noqa: E402
from mgba._pylib import ffi  # noqa: E402
from mgba_run import KEYS, plan_of  # noqa: E402

_log.silence()


def vram(core):
    return bytes(bytearray(ffi.buffer(core._native.video.vram, 0x20000)))


def dump_dma(core):
    io = core.memory.io.u16
    out = []
    for ch, base in enumerate((0xB0, 0xC0, 0xD0, 0xE0)):
        sad = io[base] | (io[base + 1] << 16)
        dad = io[base + 2] | (io[base + 3] << 16)
        cnt = io[base + 4] | (io[base + 5] << 16)
        out.append("DMA%d SAD=%08X DAD=%08X CNT=%04X len=%d"
                   % (ch, sad, dad, cnt, cnt & 0x3FFF or 0x10000))
    return " ".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("--route", required=True)
    ap.add_argument("--press-from", type=int, default=13640)
    ap.add_argument("--press-len", type=int, default=20)
    ap.add_argument("--stop-frame", type=int, default=13720)
    ap.add_argument("--off", type=lambda x: int(x, 0), default=0x11000)
    ap.add_argument("--len", type=lambda x: int(x, 0), default=0x2000)
    ap.add_argument("--max-hits", type=int, default=3)
    ap.add_argument("--max-steps", type=int, default=30000000)
    a = ap.parse_args()

    core = mgba.core.load_path(a.rom)
    if core is None:
        raise SystemExit("load failed")
    core.reset()
    frame = 0
    for span, keys in plan_of(a.route):
        if frame >= a.press_from:
            break
        mask = 0
        for k in keys.split("|"):
            if k in KEYS:
                mask |= 1 << getattr(core, KEYS[k])
        for _ in range(span):
            if frame >= a.press_from:
                break
            core.set_keys(raw=mask)
            core.run_frame()
            frame += 1
    print("at frame %d, stepping (L held to %d, then released) to %d"
          % (frame, a.press_from + a.press_len, a.stop_frame), flush=True)
    core.set_keys(raw=1 << getattr(core, KEYS["l"]))
    prev = vram(core)[a.off:a.off + a.len]
    hits = 0
    released = False
    for step in range(a.max_steps):
        core.step()
        if not released and core.frame_counter >= a.press_from + a.press_len:
            core.set_keys(raw=0)
            released = True
            print("released at step %d" % step, flush=True)
        if core.frame_counter >= a.stop_frame:
            print("reached stop frame at step %d" % step)
            open("work/gfx/p241/stepped_vram.bin", "wb").write(vram(core))
            print("pack@11C80:", vram(core)[0x11C80:0x11C80+32].hex())
            return
        cur = vram(core)[a.off:a.off + a.len]
        if cur != prev:
            n = sum(1 for x, y in zip(cur, prev) if x != y)
            if n >= 16:
                hits += 1
                print("HIT %d step=%d frame=%d pc=%08X lr=%08X regs=%s | %s"
                      % (hits, step, core.frame_counter, core.cpu.pc, core.cpu.regs[14],
                         " ".join("%08X" % core.cpu.regs[i] for i in range(13)),
                         dump_dma(core)), flush=True)
                if hits >= a.max_hits:
                    return
        prev = cur
    print("max-steps reached")


if __name__ == "__main__":
    main()
