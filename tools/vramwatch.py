#!/usr/bin/env python3
"""vramwatch.py - single-step from --step-from, log every change to a VRAM window.

Runs the route normally until --step-from, then steps the CPU holding --keys,
snapshotting a VRAM window each step. On each distinct change: step, frame,
next pc, lr, gprs, and the DMA registers (a DMA burst shows as one change
whose pc is the CNT store, with SAD = source). Stops after --max-hits
changes or --stop-frame.

  python3 -X utf8 tools/vramwatch.py "build/Hikaru no Go (English).gba" \
      --route tools/routes/beg_hint.txt --step-from 14950 --stop-frame 15120 \
      --keys left --off 0x18000 --len 0x8000 --max-hits 6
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
        if cnt:
            out.append("DMA%d SAD=%07X DAD=%07X CNT=%04X len=%d"
                       % (ch, sad, dad, cnt, cnt & 0x3FFF or 0x10000))
    return " ".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("--route", required=True)
    ap.add_argument("--step-from", type=int, required=True)
    ap.add_argument("--stop-frame", type=int, required=True)
    ap.add_argument("--keys", default="")
    ap.add_argument("--off", type=lambda x: int(x, 0), default=0x18000)
    ap.add_argument("--len", type=lambda x: int(x, 0), default=0x8000)
    ap.add_argument("--max-hits", type=int, default=6)
    ap.add_argument("--min-bytes", type=int, default=16)
    ap.add_argument("--max-steps", type=int, default=200000)
    ap.add_argument("--sav")
    a = ap.parse_args()

    core = mgba.core.load_path(a.rom)
    if core is None:
        raise SystemExit("load failed")
    core.reset()
    if a.sav:
        sram = core.memory.sram
        for i, b in enumerate(open(a.sav, "rb").read()):
            sram.u8[i] = b
    frame = 0
    for span, keys in plan_of(a.route):
        if frame >= a.step_from:
            break
        mask = 0
        for k in keys.split("|"):
            if k in KEYS:
                mask |= 1 << getattr(core, KEYS[k])
        for _ in range(span):
            if frame >= a.step_from:
                break
            core.set_keys(raw=mask)
            core.run_frame()
            frame += 1
        core.set_keys(raw=0)
    if a.keys:
        mask = 0
        for k in a.keys.split("|"):
            if k in KEYS:
                mask |= 1 << getattr(core, KEYS[k])
        core.set_keys(raw=mask)
    print("stepping from frame %d, stop %d, window %X+%X"
          % (frame, a.stop_frame, a.off, a.len), flush=True)
    prev = vram(core)[a.off:a.off + a.len]
    hits = 0
    for step in range(a.max_steps):
        core.step()
        if core.frame_counter >= a.stop_frame:
            print("reached stop frame %d at step %d" % (a.stop_frame, step))
            return
        cur = vram(core)[a.off:a.off + a.len]
        if cur != prev:
            diffs = [i for i in range(len(cur)) if cur[i] != prev[i]]
            if len(diffs) < a.min_bytes:
                prev = cur
                continue
            g = core.cpu.gprs
            print("HIT step=%d f=%d pc=%08X lr=%08X nbytes=%d first=%+d last=%+d"
                  % (step, core.frame_counter, core.cpu.pc, g[14],
                     len(diffs), diffs[0], diffs[-1]), flush=True)
            print("  gprs: " + " ".join("r%d=%08X" % (i, g[i]) for i in range(13)),
                  flush=True)
            dma = dump_dma(core)
            if dma:
                print("  " + dma, flush=True)
            prev = cur
            hits += 1
            if hits >= a.max_hits:
                print("max-hits reached")
                return
    print("max-steps reached")


if __name__ == "__main__":
    main()
