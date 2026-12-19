#!/usr/bin/env python3
"""rowtrace.py - one-frame execution trace of the record-panel row system.

Steps the CPU frame-by-frame from --step-from and logs, in step order:
  PROD  - every entry into the producer 0x08028424 (step, lr, r0=src arg,
          row-buffer snapshot at entry)
  BUF   - every step where the row-buffer window 0x0200DFF8..+LEN changes
          (step, pc, lr, new content)
  TBL   - every step where the row-table window 0x02010838..+LEN changes
          (step, pc, lr)
Stops at --stop-frame (core.frame_counter) or --max-steps.
"""
import argparse
import sys

import _boot  # noqa: F401
from mgba_env import ensure_env  # noqa: E402
ensure_env()
import mgba.core  # noqa: E402
from mgba import log as _log  # noqa: E402

_log.silence()
from mgba_run import KEYS, plan_of  # noqa: E402

PRODUCER = 0x08028424
BUF_ADDR = 0x0200DFF8
BUF_LEN = 0x68
TBL_ADDR = 0x02010838
TBL_LEN = 0x130
# fill entry (bl 0x08021680 -> 0x08025494; first observation point 0x08025496
# with lr still the caller's return 0x08021681) and the compose marker loop
# body pcs measured by pass-221 (loop lr=0x080252A3).
FILL_PC = 0x08025496
FILL_LR = 0x08021681
CMP_A = 0x08025336
CMP_B = 0x08025340
CMP_MAX_HITS = 600


def _rd(views, addr, n):
    for base, view in views:
        if base <= addr < base + len(view):
            return bytes(view[addr - base:addr - base + n])
    return b""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("--route", required=True)
    ap.add_argument("--step-from", type=int, required=True)
    ap.add_argument("--stop-frame", type=int, required=True)
    ap.add_argument("--max-steps", type=int, default=2000000)
    ap.add_argument("--sav")
    ap.add_argument("--max-buf-hits", type=int, default=400)
    ap.add_argument("--watch", default="",
                    help="comma list of hex WRAM addrs; log every change")
    a = ap.parse_args()

    core = mgba.core.load_path(a.rom)
    if core is None:
        raise SystemExit(f"mGBA could not load {a.rom}")
    core.reset()
    if a.sav:
        sram = core.memory.sram
        for i, b in enumerate(open(a.sav, "rb").read()):
            sram.u8[i] = b

    woff = BUF_ADDR - 0x02000000
    toff = TBL_ADDR - 0x02000000
    bufv, tblv = core.memory.wram.u8, core.memory.wram.u8
    romv = core.memory.rom.u8
    views = ((0x08000000, romv), (0x02000000, bufv))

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

    watch = [int(x, 16) for x in a.watch.split(",") if x.strip()]
    prev_watch = [bufv[w - 0x02000000] for w in watch]
    prev_buf = bytes(bufv[woff:woff + BUF_LEN])
    prev_tbl = bytes(tblv[toff:toff + TBL_LEN])
    buf_hits, buf_suppressed = 0, 0
    cmp_hits = 0
    print("stepping from frame %d, stop %d" % (frame, a.stop_frame), flush=True)
    for step in range(a.max_steps):
        core.step()
        pc = core.cpu.pc
        fr = core.frame_counter
        g = core.cpu.gprs
        # mGBA cpu.pc after step() = next insn; producer entry 0x08028424 is
        # push {r4-r7,lr} (2 bytes) -> first observation point is 0x08028426,
        # where lr is still the caller's return address.
        if pc == FILL_PC:
            s = _rd(views, g[1], 20)
            d = _rd(views, g[0], 24)
            print("FILL step=%d f=%d lr=%08X%s r0=%08X r1=%08X r7=%08X r4=%08X s=%s d=%s" %
                  (step, fr, g[14], " (21680)" if g[14] == FILL_LR else "",
                   g[0], g[1], g[7], g[4], s.hex(), d.hex()), flush=True)
        if (pc == CMP_A or pc == CMP_B) and cmp_hits < CMP_MAX_HITS:
            d = _rd(views, g[4], 24)
            print("CMP  step=%d f=%d pc=%08X r1=%08X r2=%08X r3=%08X r4=%08X d4=%s" %
                  (step, fr, pc, g[1], g[2], g[3], g[4], d.hex()), flush=True)
            cmp_hits += 1
        if pc in (PRODUCER, PRODUCER + 2, PRODUCER + 4):
            snap = bytes(bufv[woff:woff + BUF_LEN])
            print("PROD step=%d f=%d pc=%08X lr=%08X r0=%08X r1=%08X buf=%s" %
                  (step, fr, pc, g[14], g[0], g[1], snap.hex()), flush=True)
        cur_buf = bytes(bufv[woff:woff + BUF_LEN])
        if cur_buf != prev_buf:
            g = core.cpu.gprs
            if buf_hits < a.max_buf_hits:
                print("BUF  step=%d f=%d pc=%08X lr=%08X %s" %
                      (step, fr, pc, g[14], cur_buf[:32].hex()), flush=True)
            else:
                buf_suppressed += 1
            buf_hits += 1
            prev_buf = cur_buf
        for w, pw in zip(watch, prev_watch):
            nw = bufv[w - 0x02000000]
            if nw != pw:
                print("WATCH step=%d f=%d addr=%08X pc=%08X lr=%08X %02X->%02X"
                      % (step, fr, w, pc, g[14], pw, nw), flush=True)
                prev_watch[watch.index(w)] = nw
        cur_tbl = bytes(tblv[toff:toff + TBL_LEN])
        if cur_tbl != prev_tbl:
            g = core.cpu.gprs
            diff = ",".join("+%02X:%02X>%02X" % (i, prev_tbl[i], cur_tbl[i])
                            for i in range(TBL_LEN) if prev_tbl[i] != cur_tbl[i])
            print("TBL  step=%d f=%d pc=%08X lr=%08X %s" %
                  (step, fr, pc, g[14], diff[:96]), flush=True)
            prev_tbl = cur_tbl
        if core.frame_counter >= a.stop_frame:
            print("reached frame %d at step %d" % (core.frame_counter, step))
            return
    print("max-steps exhausted")


if __name__ == "__main__":
    main()