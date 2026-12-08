#!/usr/bin/env python3
"""Pass-102 hook follow-up: is the options underline bar PPU/tilemap-driven or a CPU
compositor sampling the VRAM tile sheet?

The record's bar tiles (87-121) are DMA-uploaded verbatim to a VRAM tile sheet at
0x0600CCE0 (gfx_underline_blit.py + block search; docs/re/underline-blit.md). The
display stage that samples the sheet is unlocated. This probe arms READ watchpoints
across the sheet (every 8 bytes - fine enough to catch the band's offset-24 row reads)
plus a WRITE watchpoint at 0x0600CCE0 as a control (the DMA provably writes there at
the options draw):

  - write control fires, no read hits  -> VRAM watchpoints work; the CPU never reads
    the sheet -> the bar is displayed by the PPU (tilemap/char-base), not a CPU blit.
  - read hits with a 0x08-region pc     -> a CPU compositor samples the sheet; that pc
    is the hook target (disasm window printed).
  - write control does NOT fire         -> segment -1 does not reach VRAM; inconclusive.

usage: gfx_underline_display.py SCRATCH_ROM [--route R] [--from N] [--frames N] [--max N]
  SCRATCH_ROM = a copy of the build (proven on a scratch, never build/).
"""
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "tools", "shared", "tools"))
from mgba_env import ensure_env, plan_of, KEYS  # noqa: E402  (boot seam, route grammar)
ensure_env()  # sys.path + the LD_PRELOAD re-exec; must precede the bindings
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB  # noqa: E402
from mgba import log as _log  # noqa: E402
import mgba.core  # noqa: E402
from mgba._pylib import ffi, lib  # noqa: E402

_log.silence()

SHEET = 0x0600CCE0        # VRAM tile sheet, DMA destination (35 tiles = 0x460 B)
SHEET_END = SHEET + 0x460
NAMES = "r0 r1 r2 r3 r4 r5 r6 r7 r8 r9 sl fp ip sp lr pc".split()


def main():
    args = sys.argv[1:]
    rom_path = args[0]
    route = os.path.join(BASE, "tools/routes/options.txt")
    frm, frames, mx = 4700, 4950, 40
    i = 1
    while i < len(args):
        if args[i] == "--route":
            route = args[i + 1]; i += 2
        elif args[i] == "--from":
            frm = int(args[i + 1], 0); i += 2
        elif args[i] == "--frames":
            frames = int(args[i + 1], 0); i += 2
        elif args[i] == "--max":
            mx = int(args[i + 1], 0); i += 2
        else:
            i += 1

    rom = open(rom_path, "rb").read()
    dis = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    core = mgba.core.load_path(rom_path)
    if core is None:
        raise SystemExit("mGBA could not load %s" % rom_path)
    core.reset()

    hits = [0]

    def entered(dbg, reason, info):
        pc = core.cpu.pc                      # FULL, unmasked
        hits[0] += 1
        if hits[0] > mx:
            return
        g = core.cpu.gprs
        print("HIT %-3d f=%-6d pc=%08X lr=%08X sp=%08X addr=%08X access=%d"
              % (hits[0], core.frame_counter, pc, g[14], g[13],
                 info.address, info.type.wp.accessType), flush=True)
        print("      " + " ".join("%s=%08X" % (n, g[k]) for k, n in enumerate(NAMES[:14])),
              flush=True)
        io = core.memory.io.u32
        base = 0x040000B0 - 0x04000000
        print("      dma " + " ".join("%08X" % io[base + 4 * k] for k in range(12)), flush=True)
        a = pc & ~1
        if 0x08000000 <= a < 0x08000000 + len(rom):
            off = a - 0x08000000
            lo = max(0, off - 24)
            for ins in dis.disasm(rom[lo:off + 4], 0x08000000 + lo):
                mark = ">>" if ins.address == a else "  "
                print("        %s %08X  %s %s" % (mark, ins.address, ins.mnemonic, ins.op_str),
                      flush=True)
        else:
            print("        (pc not in ROM region - RAM/BIOS/PPU; not disasmable)", flush=True)

    cb = ffi.callback("void (struct mDebugger*, enum mDebuggerEntryReason,"
                      " struct mDebuggerEntryInfo*)", entered)
    dbg = ffi.new("struct mDebugger *")
    dbg.core = core._core
    dbg.type = lib.DEBUGGER_CUSTOM
    lib.mDebuggerAttach(dbg, core._core)
    dbg.entered = cb

    raddrs = list(range(SHEET, SHEET_END, 8))   # read sample over the sheet
    keep = []
    armed = [False]
    frame = 0
    for span, keys in plan_of(route):
        if frame >= frames:
            break
        mask = 0
        for k in keys.split("|"):
            if k in KEYS:
                mask |= 1 << getattr(core, KEYS[k])
        for _ in range(span):
            if frame >= frames:
                break
            if frame == frm and not armed[0]:
                for ad in raddrs:
                    wp = ffi.new("struct mWatchpoint *")
                    wp.address = ad
                    wp.segment = -1
                    wp.type = lib.WATCHPOINT_READ
                    wp.condition = ffi.NULL
                    dbg.platform.setWatchpoint(dbg.platform, wp)
                    keep.append(wp)
                wp = ffi.new("struct mWatchpoint *")   # write control (the DMA dest)
                wp.address = SHEET
                wp.segment = -1
                wp.type = lib.WATCHPOINT_WRITE
                wp.condition = ffi.NULL
                dbg.platform.setWatchpoint(dbg.platform, wp)
                keep.append(wp)
                armed[0] = True
                print("armed %d read wp(s) + 1 write control at 0x%08X, frame %d"
                      % (len(raddrs), SHEET, frame), flush=True)
            core.set_keys(raw=mask)
            core.run_frame()
            frame += 1
        core.set_keys(raw=0)
    print("ran %d frames, %d hits" % (frame, hits[0]))


if __name__ == "__main__":
    main()