#!/usr/bin/env python3
"""Pass-102 follow-up: find the options-screen underline blit's call site.

ramwp masks the PC to 24 bits (`core.cpu.pc & 0xFFFFFF`) and disassembles from the
masked value, so a 35-tile read watchpoint over the record (tiles 87-121) at the
options draw reported `pc=0x1C` with logo-data disasm. This sibling re-runs the same
watchpoint but prints the FULL 32-bit pc, all 16 GP regs, SP, a correctly-aligned
Thumb disasm window, and the DMA0-3 registers, so the record reads at the options
draw can be told apart:

  - a 0x08-region pc with a `ldrh/ldr` from a 0x083C2xxx source  = a CPU blit loop
    (the hook target - divert this call site);
  - a BIOS/RAM/garbage pc with a DMA channel sourcing 0x083C2xxx   = a tile-sheet
    upload (the hook must instead intercept the DMA setup / the VRAM compositor).

usage: gfx_underline_blit.py SCRATCH_ROM [--route R] [--from N] [--frames N] [--max N]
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

REC = 0x083C2044          # options-screen record, ROM-resident (pass 86/97/102)
NAMES = "r0 r1 r2 r3 r4 r5 r6 r7 r8 r9 sl fp ip sp lr pc".split()


def main():
    args = sys.argv[1:]
    rom_path = args[0]
    route = os.path.join(BASE, "tools/routes/options.txt")
    frm, frames, mx = 4700, 5300, 6
    i = 1
    while i < len(args):
        if args[i] == "--route":
            route = args[i + 1]; i += 2
        elif args[i] == "--from":
            frm = int(args[i + 1]); i += 2
        elif args[i] == "--frames":
            frames = int(args[i + 1]); i += 2
        elif args[i] == "--max":
            mx = int(args[i + 1]); i += 2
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
        # DMA0-3 SA/DA/CNT (0x040000B0..0x040000DC) as u32: the sourcing channel shows
        # the record address (0x083C2xxx) and a VRAM destination (0x0600xxxx). The io view
        # is BASE_IO-relative, so the offset is the register address minus 0x04000000.
        io = core.memory.io.u32
        base = 0x040000B0 - 0x04000000
        print("      dma " + " ".join("%08X" % io[base + 4 * k] for k in range(12)), flush=True)
        # correctly-aligned Thumb disasm window around the firing instruction
        a = pc & ~1
        if 0x08000000 <= a < 0x08000000 + len(rom):
            off = a - 0x08000000
            lo = max(0, off - 24)
            for ins in dis.disasm(rom[lo:off + 4], 0x08000000 + lo):
                mark = ">>" if ins.address == a else "  "
                print("        %s %08X  %s %s" % (mark, ins.address, ins.mnemonic, ins.op_str),
                      flush=True)
        else:
            print("        (pc not in ROM region - RAM/BIOS; not disasmable from the file)",
                  flush=True)

    cb = ffi.callback("void (struct mDebugger*, enum mDebuggerEntryReason,"
                      " struct mDebuggerEntryInfo*)", entered)
    dbg = ffi.new("struct mDebugger *")
    dbg.core = core._core
    dbg.type = lib.DEBUGGER_CUSTOM
    lib.mDebuggerAttach(dbg, core._core)
    dbg.entered = cb

    addrs = [REC + 32 * t for t in range(87, 122)]   # tiles 87-121, tile-aligned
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
                for ad in addrs:
                    wp = ffi.new("struct mWatchpoint *")
                    wp.address = ad
                    wp.segment = -1
                    wp.type = lib.WATCHPOINT_READ
                    wp.condition = ffi.NULL
                    dbg.platform.setWatchpoint(dbg.platform, wp)
                    keep.append(wp)
                armed[0] = True
                print("armed %d read watchpoint(s) from 0x%08X at frame %d"
                      % (len(addrs), addrs[0], frame), flush=True)
            core.set_keys(raw=mask)
            core.run_frame()
            frame += 1
        core.set_keys(raw=0)
    print("ran %d frames, %d hits" % (frame, hits[0]))


if __name__ == "__main__":
    main()