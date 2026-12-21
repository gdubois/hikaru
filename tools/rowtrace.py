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
# compose entry 0x080250E0 is push {r4-r7,lr} -> observe at +2, where r0
# (draw-loop end bound) and r4 (struct ptr) are still the caller's values.
COMPOSE_PC = 0x080250E2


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
    ap.add_argument("--keys", default="",
                    help="keys held during the stepping phase (e.g. a)")
    ap.add_argument("--state", help="raw .ss0: warp into it, skip the route; "
                    "--stop-frame then counts frames from the state")
    a = ap.parse_args()

    core = mgba.core.load_path(a.rom)
    if core is None:
        raise SystemExit(f"mGBA could not load {a.rom}")
    core.reset()
    if a.state:
        if not core.load_raw_state(open(a.state, "rb").read()):
            raise SystemExit(f"{a.state} is not an mGBA state for this ROM")
    if a.sav:  # raw states do not carry SRAM; restore it or saves read as empty
        sram = core.memory.sram
        for i, b in enumerate(open(a.sav, "rb").read()):
            sram.u8[i] = b

    woff = BUF_ADDR - 0x02000000
    toff = TBL_ADDR - 0x02000000
    bufv, tblv = core.memory.wram.u8, core.memory.wram.u8
    romv = core.memory.rom.u8
    views = ((0x08000000, romv), (0x02000000, bufv))

    frame = core.frame_counter if a.state else 0
    stop_at = frame + a.stop_frame if a.state else a.stop_frame
    for span, keys in plan_of(a.route) if not a.state else []:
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
    draw_top_hits = 0
    drawloop_hits = 0
    mwrite_hits = 0
    if a.keys:
        mask = 0
        for k in a.keys.split("|"):
            if k in KEYS:
                mask |= 1 << getattr(core, KEYS[k])
        core.set_keys(raw=mask)
    print("stepping from frame %d, stop %d" % (frame, stop_at), flush=True)
    for step in range(a.max_steps):
        core.step()
        pc = core.cpu.pc
        fr = core.frame_counter
        g = core.cpu.gprs
        # mGBA cpu.pc after step() = next insn; producer entry 0x08028424 is
        # push {r4-r7,lr} (2 bytes) -> first observation point is 0x08028426,
        # where lr is still the caller's return address.
        if pc == 0x08025520:
            g = core.cpu.gprs
            print("QCALL step=%d f=%d struct=%08X buf=%08X r7=%08X buf48=%s"
                  % (step, fr, g[0], g[1], g[7],
                     " ".join("%02x" % bufv[i] for i in range(woff, woff + 48))), flush=True)
        if pc == 0x08028B70:
            g = core.cpu.gprs
            print("QUEUE step=%d f=%d struct=%08X buf=%08X len=%d"
                  % (step, fr, g[0], g[1], g[2]), flush=True)
        if pc == 0x08025494:
            g = core.cpu.gprs
            base = g[4] - 0x02000000
            print("FILLIN step=%d f=%d r4=%08X off=%d cnt=%d buf=%s"
                  % (step, fr, g[4], bufv[base + 0x10] if 0 <= base < 0x10000 else -1,
                     bufv[base + 0x11] if 0 <= base < 0x10000 else -1,
                     " ".join("%02x" % bufv[i] for i in range(woff, woff + 48))), flush=True)
        if pc == 0x0802538A or pc == 0x08025174:
            g = core.cpu.gprs
            print("PRODRET step=%d f=%d pc=%08X r0=%d r4=%08X"
                  % (step, fr, pc, g[0], g[4]), flush=True)
        if pc == 0x08028A66:
            g = core.cpu.gprs
            print("MEASURE step=%d f=%d r0=%08X r2=%08X buf=%s" %
                  (step, fr, g[0], g[2],
                   " ".join("%02x" % bufv[g[0] - 0x02000000 + i] for i in range(48))
                   if 0x02000000 <= g[0] < 0x02040000 - 48 else "?"), flush=True)
        if pc == 0x08028B96:
            g = core.cpu.gprs
            print("DRAW94 step=%d f=%d r0=%08X r1=%d txt=%s" %
                  (step, fr, g[0], g[1],
                   " ".join("%02x" % bufv[g[0] - 0x02000000 + i] for i in range(48))
                   if 0x02000000 <= g[0] < 0x02040000 - 48 else "?"), flush=True)
        if pc == 0x08025320:
            g = core.cpu.gprs
            print("MARK step=%d f=%d r4=%08X off=%d cnt=%d"
                  % (step, fr, g[4], bufv[g[4] - 0x02000000 + 0x10] if 0x02000000 <= g[4] < 0x02010000 else -1,
                     bufv[g[4] - 0x02000000 + 0x11] if 0x02000000 <= g[4] < 0x02010000 else -1), flush=True)
        if pc == 0x0802528E:
            g = core.cpu.gprs
            print("HDREXIT step=%d f=%d r4=%08X r3=%d r2=%d" % (step, fr, g[4], g[3], g[2]), flush=True)
        if pc == 0x08022024 and draw_top_hits < 100000:
            g = core.cpu.gprs
            e = g[0]
            if step > 79000 and draw_top_hits < 8:
                print("PLOTBUF step=%d f=%d buf=%s" % (step, fr, bytes(bufv[woff:woff+64]).hex()), flush=True)
            def _w(a, n):
                if 0x02000000 <= a < 0x02000000 + len(bufv) - n:
                    return bytes(bufv[a - 0x02000000:a - 0x02000000 + n]).hex()
                return "?"
            en = _w(e, 8)
            eptr = int.from_bytes(bytes.fromhex(en[:8]), "little") if en != "?" else 0
            print("PLOT step=%d f=%d struct=%08X structb=%s entry=%08X entryb=%s"
                  % (step, fr, e, _w(e, 0x20), eptr, _w(eptr, 16)), flush=True)
        if pc == 0x080252C6:
            g = core.cpu.gprs
            draw_top_hits += 1
            if draw_top_hits <= 40:
                print("DRAW step=%d f=%d r1=%08X r2=%08X r3=%08X r5=%08X buf0=%02X"
                      % (step, fr, g[1], g[2], g[3], g[5],
                         bufv[woff + g[3]] if 0 <= g[3] < BUF_LEN else -1), flush=True)
        if pc == 0x0802545C:
            g = core.cpu.gprs
            drawloop_hits += 1
            if drawloop_hits <= 80:
                p = _rd(views, g[4], 4)
                pv = int.from_bytes(p, "little") if len(p) == 4 else 0
                n4 = _rd(views, g[4] + 4, 4)
                nv = int.from_bytes(n4, "little") if len(n4) == 4 else 0
                gb = _rd(views, pv + 3, 1) if pv else b""
                print("DRAWLOOP step=%d f=%d r4=%08X ptr=%08X next=%08X byte3=%s"
                      % (step, fr, g[4], pv, nv, gb.hex() if gb else "?"), flush=True)
        if pc in (0x08025332, 0x0802533C, 0x08025358):
            g = core.cpu.gprs
            mwrite_hits += 1
            if mwrite_hits <= 120:
                print("MWRITE step=%d f=%d pc=%08X r0=%08X r2=%08X r4=%08X s10=%02X s11=%02X"
                      % (step, fr, pc, g[0], g[2], g[4],
                         bufv[g[4] - 0x02000000 + 0x10] if 0x02000000 <= g[4] < 0x02000000 + len(bufv) - 0x12 else -1,
                         bufv[g[4] - 0x02000000 + 0x11] if 0x02000000 <= g[4] < 0x02000000 + len(bufv) - 0x12 else -1), flush=True)
        if pc == COMPOSE_PC:
            g = core.cpu.gprs
            r0 = g[0]
            if 0x02000000 <= r0 < 0x02000000 + len(bufv) - 0x14:
                o = r0 - 0x02000000
                st = bytes(bufv[o:o + 0x14]).hex()
            else:
                st = "r0 outside WRAM"
            print("COMP step=%d f=%d lr=%08X r0=%08X r1=%08X r2=%08X r3=%08X r4=%08X r5=%08X r8=%08X r9=%08X r10=%08X struct=%s"
                  % (step, fr, g[14], r0, g[1], g[2], g[3], g[4], g[5], g[8], g[9], g[10], st), flush=True)
            if 0x02000000 <= g[1] < 0x02000000 + len(bufv) - 40:
                print("    SRC r1=%08X %s" % (g[1],
                      bytes(bufv[g[1] - 0x02000000:g[1] - 0x02000000 + 40]).hex()), flush=True)
        if pc == FILL_PC:
            s = _rd(views, g[1], 20)
            if 0x03000000 <= g[1] < 0x03000000 + len(core.memory.iwram.u8) - 40:
                s = bytes(core.memory.iwram.u8[g[1] - 0x03000000:g[1] - 0x03000000 + 40]).hex()
            d = _rd(views, g[0], 24)
            print("FILL step=%d f=%d lr=%08X%s r0=%08X r1=%08X r7=%08X r4=%08X s=%s d=%s" %
                  (step, fr, g[14], " (21680)" if g[14] == FILL_LR else "",
                   g[0], g[1], g[7], g[4], s if isinstance(s, str) else s.hex(), d.hex()), flush=True)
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
        if core.frame_counter >= stop_at:
            print("reached frame %d at step %d" % (core.frame_counter, step))
            return
    print("max-steps exhausted")


if __name__ == "__main__":
    main()