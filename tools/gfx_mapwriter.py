#!/usr/bin/env python3
"""Pass-106: find the code that writes the options-screen BG1 tilemap cells.

The underline bar's length is set by BG1's tilemap cells (VRAM 0xE800, map; pass 105),
which are not a verbatim ROM blob - runtime-written. The record's bar tiles reach the
screen via DMA->sheet->PPU (pass 102), so the only lever for equal-length bars is the
writer of the map cells themselves. This probe arms WRITE watchpoints on named map
cells (default: the start/end of each of the three bars' runs, plus one cell past the
RENAME band's end) at the options draw and prints, per hit: the FULL 32-bit pc, lr,
all GPRs, the DMA0-3 registers and a capstone window around the pc.

  - pc in the 0x08 region  -> a CPU writes the map; that function is the hook target
    (or reads a width from a table - check the disasm for an ldrh/ldrb source).
  - pc=0x1C (DMA)          -> the map arrives by DMA; the DMA source register tells
    whether the source is ROM (stage-editable blob) or a WRAM staging buffer (watch
    that buffer next to find the CPU code that fills it).

usage: gfx_mapwriter.py SCRATCH_ROM [--route R] [--from N] [--frames N] [--max N]
                                 [--addrs HEX,HEX,...]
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

# BG1 map cells at the options frame (VRAM 0xE800 + cell*2; cell = row*32+col):
#   RENAME band  row3 col7-17 -> 0xE8CE..0xE8E8   (idx 103-113, x56-143)
#   RENAME lower row4 col7-17 -> 0xE90E..0xE92C   (gap at col16)
#   ERASE band   row8 col7-25 -> 0xEA0E..0xEA2C   (idx 67-49, x56-207, 19 cells)
#   END band     row12 col7-11 -> 0xEB0E..0xEB16  (idx 29-25, x56-95)
#   END lower    row13 col7-11 -> 0xEB6E..0xEB7E
DEFAULT_ADDRS = [
    0x0600E8CE,  # RENAME band start (row3 col7)
    0x0600E8E8,  # RENAME band end   (row3 col17)
    0x0600E8EA,  # row3 col18 - one cell past the band end: fires only if the
                 # writer lays down a fixed 19-cell row
    0x0600E90E,  # RENAME lower start (row4 col7)
    0x0600EA0E,  # ERASE band start   (row8 col7)
    0x0600EB0E,  # END band start     (row12 col7)
    0x0600EB6E,  # END lower start    (row13 col7)
]
SHEET = 0x0600CCE0        # DMA'd bar-tile sheet destination (write control)
NAMES = "r0 r1 r2 r3 r4 r5 r6 r7 r8 r9 sl fp ip sp lr pc".split()


def main():
    args = sys.argv[1:]
    rom_path = args[0]
    route = os.path.join(BASE, "tools/routes/options.txt")
    frm, frames, mx = 4600, 5301, 40
    addrs = list(DEFAULT_ADDRS)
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
        elif args[i] == "--addrs":
            addrs = [int(x, 0) for x in args[i + 1].split(",")]; i += 2
        else:
            raise SystemExit("unknown arg %s" % args[i])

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
                for ad in addrs + [SHEET]:
                    wp = ffi.new("struct mWatchpoint *")
                    wp.address = ad
                    wp.segment = -1
                    wp.type = lib.WATCHPOINT_WRITE
                    wp.condition = ffi.NULL
                    dbg.platform.setWatchpoint(dbg.platform, wp)
                    keep.append(wp)
                armed[0] = True
                print("armed %d write wp(s) at frame %d: %s"
                      % (len(addrs), frame, " ".join("%08X" % a for a in addrs)), flush=True)
            core.set_keys(raw=mask)
            core.run_frame()
            frame += 1
        core.set_keys(raw=0)
    print("ran %d frames, %d hits" % (frame, hits[0]))


if __name__ == "__main__":
    main()