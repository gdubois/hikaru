#!/usr/bin/env python3
"""Trace dialog writer calls for the confirm Yes/No box.

Runs the repro_erase route to --step-from, then steps the CPU logging:
  CAVE   - after the cave BL at 0x08022946 (pc 0x0802294A): r0 = glyph-count x2
  MEAS   - after the render-loop measure BL at 0x08027F3E (pc 0x08027F42): r0
  WRITE  - at glyph-writer entry 0x0802822E: r0=strip, r1=position, r2=glyph,
           r3=classify (0 = single byte)
  DRAW   - at 0x08028052 (bl 0x08005084): r0=+4, r1=first tile, r2=last tile,
           r3=strip
Usage: python3 -X utf8 tools/dlg_trace.py ROM --step-from F --stop-frame F
"""
import argparse
import struct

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
    ap.add_argument("--route", default="tools/routes/repro_erase.txt")
    ap.add_argument("--step-from", type=int, default=5000)
    ap.add_argument("--stop-frame", type=int, default=5400)
    ap.add_argument("--max-steps", type=int, default=3000000)
    a = ap.parse_args()

    core = mgba.core.load_path(a.rom)
    if core is None:
        raise SystemExit("mGBA could not load %s" % a.rom)
    core.reset()
    frame = 0
    pending = []
    for span, keys in plan_of(a.route):
        if frame >= a.step_from:
            pending.append((span, keys))
            continue
        mask = 0
        for k in keys.split("|"):
            if k in KEYS:
                mask |= 1 << getattr(core, KEYS[k])
        for _ in range(span):
            if frame >= a.step_from:
                pending.append((span - _, keys))
                break
            core.set_keys(raw=mask)
            core.run_frame()
            frame += 1
        core.set_keys(raw=0)
    print("stepping from frame %d, stop %d" % (frame, a.stop_frame), flush=True)
    dumped = False
    stage_prev = None
    _pend_idx = 0
    _pend_left = pending[0][0] if pending else 0
    _pend_mask = 0
    if pending:
        _pend_mask = 0
        for k in pending[0][1].split("|"):
            if k in KEYS:
                _pend_mask |= 1 << getattr(core, KEYS[k])
    core.set_keys(raw=_pend_mask)
    for step in range(a.max_steps):
        pc_before = core.cpu.pc
        core.step()
        if core.frame_counter > frame:
            frame = core.frame_counter
            if _pend_idx < len(pending):
                _pend_left -= 1
                if _pend_left <= 0:
                    _pend_idx += 1
                    if _pend_idx < len(pending):
                        _pend_left = pending[_pend_idx][0]
                        _pend_mask = 0
                        for k in pending[_pend_idx][1].split("|"):
                            if k in KEYS:
                                _pend_mask |= 1 << getattr(core, KEYS[k])
                    else:
                        _pend_mask = 0
                core.set_keys(raw=_pend_mask)
        if core.frame_counter >= a.step_from and core.frame_counter <= a.step_from + 1:
            cur = bytes(core.memory.iwram.u8[0x6EA8:0x6ED8])
            if cur != stage_prev:
                print("ISTAGE step=%d f=%d pc_before=%06X pc=%06X cur=%s" % (step, core.frame_counter, pc_before, core.cpu.pc, cur.hex()), flush=True)
                stage_prev = cur
            curw = bytes(core.memory.wram.u8[0x5F98:0x5FE8])
            if curw != getattr(main, "_wp", None):
                print("WRAM-STAGE step=%d f=%d pc_before=%06X pc=%06X cur=%s" % (step, core.frame_counter, pc_before, core.cpu.pc, curw.hex()), flush=True)
                main._wp = curw
            d0 = bytes(core.memory.wram.u8[0x5B98:0x5BA0])
            if d0 != getattr(main, "_d0", None):
                print("DEF67C step=%d f=%d pc_before=%06X pc=%06X cur=%s" % (step, core.frame_counter, pc_before, core.cpu.pc, d0.hex()), flush=True)
                main._d0 = d0
            d1 = bytes(core.memory.wram.u8[0x5F98:0x5FA0])
            if d1 != getattr(main, "_d1", None):
                print("DEFA7C step=%d f=%d pc_before=%06X pc=%06X cur=%s" % (step, core.frame_counter, pc_before, core.cpu.pc, d1.hex()), flush=True)
                main._d1 = d1
        if a.step_from <= core.frame_counter <= a.step_from + 1:
            _a8 = bytes(core.memory.wram.u8[0x5608:0x560C])
            if _a8 != getattr(main, "_a8", None):
                print("ANCHOR8 step=%d f=%d pc_before=%06X val=%s" % (step, core.frame_counter, pc_before, _a8.hex()), flush=True)
                main._a8 = _a8
        if not dumped and core.frame_counter >= a.stop_frame:
            print("DISPCNT: %04X" % core.memory.io.u16[0], flush=True)
            import struct as _st
            needle = _st.pack("<HHHH", 0x0040, 0x4082, 0x0320, 0)
            for region, mem in [("wram", core.memory.wram.u8), ("iwram", core.memory.iwram.u8)]:
                b = bytes(mem)
                idx = 0
                while True:
                    j = b.find(needle, idx)
                    if j < 0: break
                    print("OAM-STAGE %s @+0x%X (abs %08X)" % (region, j, 0x02000000 if region == "ewram" else 0x03000000 + j), flush=True)
                    idx = j + 1
            oam = bytes(core.memory.oam.u8)
            for e in range(32):
                a0, a1, a2, a3 = struct.unpack_from("<HHHH", oam, e * 8)
                print("OAM #%d a0=%04X a1=%04X a2=%04X a3=%04X" % (e, a0, a1, a2, a3), flush=True)
            v0 = core.memory.vram.u8
            for blk in range(8):
                base = blk * 0xC00
                hits = []
                for ti in range(0x320, 0x328):
                    for off in range(0, 0xC00, 2):
                        if (v0[base + off] | (v0[base + off + 1] << 8)) & 0x3FF == ti:
                            hits.append("blk%d tile%03X@%03X raw%04X" % (blk, ti, off, v0[base + off] | (v0[base + off + 1] << 8)))
                if hits:
                    print("SCREENBLOCK hits:", hits[:10], flush=True)
            v = core.memory.vram.u8
            hay = bytes(v[:0x18000])
            for name, needle in [
                ("Y-top", bytes([0x00, 0x00, 0x00, 0x00, 0x22, 0x00, 0x00, 0x22])),
                ("e-top", bytes([0x31, 0x02, 0x20, 0x23, 0x32, 0x01, 0x00, 0x32])),
                ("s-top", bytes([0x20, 0x33, 0x32, 0x02, 0x00, 0x21, 0x22, 0x00])),
                ("N-top", bytes([0x00, 0x00, 0x00, 0x00, 0x21, 0x02, 0x10, 0x12])),
                ("o-top", bytes([0x32, 0x03, 0x20, 0x23, 0x32, 0x23, 0x20, 0x23])),
            ]:
                idx = 0
                hits = []
                while True:
                    j = hay.find(needle, idx)
                    if j < 0: break
                    hits.append("0x%X" % j)
                    idx = j + 1
                print("VRAM-SEARCH f=%d %s: %s" % (core.frame_counter, name, hits[:6]), flush=True)
            dumped = True
        pc = core.cpu.pc
        fr = core.frame_counter
        if pc == 0x08004C80:
            g = core.cpu.gprs
            main._c80_n = getattr(main, "_c80_n", 0) + 1
            def _rd2(a, n):
                if 0x02000000 <= a < 0x02040000: return bytes(core.memory.wram.u8[a - 0x02000000:a - 0x02000000 + n])
                if 0x03000000 <= a < 0x03008000: return bytes(core.memory.iwram.u8[a - 0x03000000:a - 0x03000000 + n])
                return b""
            print("C80 #%d step=%d f=%d entry=%08X src=%08X count=%d srcdump=%s lr=%08X" % (main._c80_n, step, fr, g[0], g[1], g[2], _rd2(g[1], 48).hex(), g[14]), flush=True)
        if pc == 0x080028224:
            g = core.cpu.gprs
            main._meas_n = getattr(main, "_meas_n", 0) + 1
            print("MEAS #%d step=%d f=%d str=%08X width=%d" % (main._meas_n, step, fr, g[4], g[0]), flush=True)
            if main._meas_n >= 100000:
                break
        _sh = bytes(core.memory.wram.u8[0x5F98:0x5FA0])
        if _sh != getattr(main, "_sh0", None):
            print("SH0 step=%d f=%d pc_before=%06X pc=%06X cur=%s" % (step, fr, pc_before, pc, _sh.hex()), flush=True)
            main._sh0 = _sh
        if pc_before == 0x08005814:
            print("BL5814 step=%d f=%d pc_after=%06X lr=%08X" % (step, fr, pc, core.cpu.gprs[14]), flush=True)
            main._after_bl = 3
        if getattr(main, "_after_bl", 0) > 0 and pc_before != 0x08005814:
            print("AFTERBL step=%d pc_before=%06X pc=%06X" % (step, pc_before, pc), flush=True)
            main._after_bl -= 1
        if pc == 0x0809FF4A:
            print("HIT9FF4A step=%d pc=%06X" % (step, pc), flush=True)
        if 0x0809FF48 <= (pc & ~1) < 0x0809FF6C:
            _cn = getattr(main, "_cave_pc_n", 0) + 1
            main._cave_pc_n = _cn
            if _cn <= 20:
                print("CAVEPCT step=%d f=%d pc=%06X pc_before=%06X" % (step, fr, pc, pc_before), flush=True)
        if (pc & ~1) == 0x0809FF4A:
            g = core.cpu.gprs
            _xoff = 0
            if 0x02000000 <= g[6] < 0x02040000:
                import struct as _st2
                _xoff = _st2.unpack_from("<h", bytes(core.memory.wram.u8[g[6] - 0x02000000:g[6] - 0x02000000 + 8]), 2)[0]
            _sp = g[13]
            _saved_lr = 0
            if 0x02000000 <= _sp < 0x02040000:
                import struct as _st3
                _saved_lr = _st3.unpack_from("<I", bytes(core.memory.wram.u8[_sp - 0x02000000:_sp - 0x02000000 + 0x5C]), 0x58)[0]
            elif 0x03000000 <= _sp < 0x03008000:
                import struct as _st3
                _saved_lr = _st3.unpack_from("<I", bytes(core.memory.iwram.u8[_sp - 0x03000000:_sp - 0x03000000 + 0x5C]), 0x58)[0]
            print("CAVE step=%d f=%d r1(x)=%d r5=%08X r6=%08X x_off=%d r10=%08X lr=%08X sp=%08X saved_lr58=%08X" % (step, fr, g[1], g[5], g[6], _xoff, g[10], g[14], _sp, _saved_lr), flush=True)
            if getattr(main, "_stkdump", 0) < 3:
                main._stkdump = getattr(main, "_stkdump", 0) + 1
                if 0x03000000 <= _sp < 0x03008000:
                    _sw = bytes(core.memory.iwram.u8[_sp - 0x03000000:_sp - 0x03000000 + 0x70])
                    print("  STACK:", " ".join("%08X" % struct.unpack_from("<I", _sw, i)[0] for i in range(0, 0x70, 4)), flush=True)
        if pc == 0x0800561E:
            g = core.cpu.gprs
            def _rd(a, n):
                if 0x02000000 <= a < 0x02040000: return bytes(core.memory.wram.u8[a - 0x02000000:a - 0x02000000 + n])
                if 0x03000000 <= a < 0x03008000: return bytes(core.memory.iwram.u8[a - 0x03000000:a - 0x03000000 + n])
                return b""
            import struct as _s
            ab = _rd(g[1], 8)
            ax, ay = (_s.unpack_from("<ii", ab, 0) if len(ab) >= 8 else (-1, -1))
            main._anchor_n = getattr(main, "_anchor_n", 0) + 1
            print("ANCHOR #%d step=%d f=%d entry=%08X anchor_ptr=%08X anchor_x=%d anchor_y=%d lr=%08X" % (main._anchor_n, step, fr, g[0], g[1], ax, ay, g[14]), flush=True)
            if main._anchor_n >= 100000:
                break
        if fr >= a.stop_frame:
            break
        g = core.cpu.gprs
        if pc == 0x0809FF22:
            print("CAVE-ENTRY step=%d f=%d r0=%08X (string ptr)" % (step, fr, g[0]), flush=True)
        elif pc == 0x0809FF40:
            print("CAVE-DONE step=%d f=%d r5=%d" % (step, fr, g[5]), flush=True)
        elif pc == 0x0802294A:
            print("CAVE step=%d f=%d r0=%d (glyphs x2)" % (step, fr, g[0]), flush=True)
        elif pc == 0x08027F42:
            print("MEAS step=%d f=%d r0=%d (halfwidth)" % (step, fr, g[0]), flush=True)
        elif pc == 0x0802822E:
            print("WRITE step=%d f=%d strip=%08X pos=%d glyph=%d cls=%d"
                  % (step, fr, g[0], g[1], g[2], g[3]), flush=True)
        elif pc == 0x08028052:
            print("DRAW step=%d f=%d r0=%08X first=%d last=%d strip=%08X"
                  % (step, fr, g[0], g[1], g[2], g[3]), flush=True)
        elif pc == 0x0800516E:
            print("DMA-SRC step=%d f=%d src=%08X" % (step, fr, g[0]), flush=True)
        elif pc == 0x08005176:
            print("DMA-DST step=%d f=%d dst=%08X len=%08X" % (step, fr, g[0], g[1]), flush=True)
        elif pc == 0x08028034:
            w = bytes(core.memory.wram.u8)
            print("ENTFULL f=%d:" % fr, flush=True)
            for e in range(24):
                off = 0x02005598 - 0x02000000 + e * 12
                print("  ent[%d]:" % e, " ".join("%02x" % w[off + i] for i in range(12)), flush=True)
            print("ENTRY-TABLE f=%d:" % fr, flush=True)
            print("OPT @0200551C:", " ".join("%02x" % w[0x0200551C - 0x02000000 + i] for i in range(0x80)), flush=True)
            print("ENT @02005B98:", " ".join("%02x" % w[0x0200551C + 0x67C - 0x02000000 + i] for i in range(0x80)), flush=True)
        elif pc == 0x08028056:
            print("AFTER-DRAW step=%d f=%d" % (step, fr), flush=True)
            base = core.cpu.sp + 0x204
            iw = core.memory.iwram.u8
            print("STRIP %08X:" % base, " ".join("%02x" % iw[base - 0x03000000 + i] for i in range(0x180)), flush=True)
            v = core.memory.vram.u8
            print("VRAM 06010000:", " ".join("%02x" % v[i] for i in range(0x180)), flush=True)
            print("VRAM 06000000:", " ".join("%04x" % (v[2*i] | (v[2*i+1] << 8)) for i in range(0x80)), flush=True)
            for ty in range(5, 12):
                print("TM y=%d:" % ty, " ".join("%04x" % (v[2*(ty*32 + tx)] | (v[2*(ty*32 + tx) + 1] << 8)) for tx in range(18, 30)), flush=True)
            needle = bytes([0x00, 0x00, 0x00, 0x00, 0x22, 0x00, 0x00, 0x22])  # 'Y' top
            hay = bytes(v[:0x18000])
            idx = 0
            while True:
                j = hay.find(needle, idx)
                if j < 0: break
                print("Y-top found at VRAM +0x%X" % j, flush=True)
                idx = j + 1
            needle2 = bytes([0x31, 0x02, 0x20, 0x23, 0x32, 0x01, 0x00, 0x32])  # 'e' top
            idx = 0
            while True:
                j = hay.find(needle2, idx)
                if j < 0: break
                print("e-top found at VRAM +0x%X" % j, flush=True)
                idx = j + 1
            needle3 = bytes([0x20, 0x33, 0x32, 0x02, 0x00, 0x21, 0x22, 0x00])  # 's' top
            idx = 0
            while True:
                j = hay.find(needle3, idx)
                if j < 0: break
                print("s-top found at VRAM +0x%X" % j, flush=True)
                idx = j + 1
        elif pc == 0x080280E2:
            print("FINAL-DRAW step=%d f=%d r0=%08X first=%d last=%d strip=%08X sp=%08X"
                  % (step, fr, g[0], g[1], g[2], g[3], core.cpu.sp), flush=True)
            base = core.cpu.sp + 0x204
            iw = core.memory.iwram.u8
            print("STRIP %08X:" % base, " ".join("%02x" % iw[base - 0x03000000 + i] for i in range(0x180)), flush=True)
    print("done at frame", core.frame_counter)


if __name__ == "__main__":
    main()
