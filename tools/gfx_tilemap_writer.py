#!/usr/bin/env python3
"""Pass 137: who writes the options-screen BG1 tilemap (VRAM 0x0600E800, 0x800 bytes)?

Sibling of tools/shared/tools/ramwp.py with the one thing that probe masks away: the
FULL 32-bit pc/lr. ramwp prints `pc & 0xFFFFFF`, so a ROM writer shows as a bare
offset (and a DMA write as 0x1C) - pass 102 had to re-implement the hit printer for
exactly this. Here the pc is whole, the disasm is taken at the true address, and each
hit also dumps DMA0-3 SA/DA/CNT so a hardware-DMA writer (async, pc meaningless) is
distinguishable from a CPU store.

  python3 -X utf8 tools/gfx_tilemap_writer.py ROM --route tools/routes/options.txt \
      --from 4600 --frames 5300 --range 0x0600E800:0x800:2 [--type write] [--max 40]

Range is start:len[:step] like ramwp. A u16 cell grid needs step 2 for full coverage
(0x800/2 = 1024 watchpoints; mGBA handles it, ~1 run of the options route).
"""
import argparse
import collections
import os
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))

# Pure helpers and constants stay at module level so a pytest session can import
# them. The mGBA/capstone bindings load lazily inside main(): importing them runs
# the LD_PRELOAD boot seam, which re-execs the process and would kill pytest.

NAMES = "r0 r1 r2 r3 r4 r5 r6 r7 r8 r9 sl fp ip".split()
SEGS = (("iwram", 0x03000000), ("wram", 0x02000000),
        ("vram", 0x06000000), ("sram", 0x0E000000))


def parse_range(spec, default_step=2):
    """'START:LEN[:STEP]' -> watchpoint addresses, one every STEP bytes (default 2,
    so a u16 tilemap cell grid is fully covered)."""
    parts = [int(x, 0) for x in spec.split(":")]
    step = parts[2] if len(parts) > 2 else default_step
    return list(range(parts[0], parts[0] + parts[1], step))


def segment_for(addr):
    """GBA CPU address -> (segment name, base) or None; each segment spans 1 MB."""
    for name, base in SEGS:
        if base <= addr < base + 0x100000:
            return name, base
    return None


def main():
    # Lazy: importing the bindings re-execs the process (LD_PRELOAD shim), which
    # would kill a pytest session that only wants the pure helpers above.
    sys.path.insert(0, os.path.join(TOOLS, "shared", "tools"))
    from mgba_env import ensure_env, parse_pokes, KEYS, plan_of
    ensure_env()
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
    from mgba import log as _log
    import mgba.core
    from mgba._pylib import ffi, lib
    _log.silence()
    TYPES = {"write": lib.WATCHPOINT_WRITE, "read": lib.WATCHPOINT_READ,
             "rw": lib.WATCHPOINT_RW, "change": lib.WATCHPOINT_WRITE_CHANGE}

    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("--route", required=True)
    ap.add_argument("--frames", type=int, required=True)
    ap.add_argument("--from", dest="frm", type=int, default=0)
    ap.add_argument("--addr", type=lambda x: int(x, 0))
    ap.add_argument("--range", help="START:LEN[:STEP] - one watchpoint every STEP (default 2)")
    ap.add_argument("--type", default="write", choices=sorted(TYPES))
    ap.add_argument("--max", type=int, default=40, help="detailed hits to print")
    ap.add_argument("--poke", action="append", default=[],
                    help="FRAME:ADDR:VAL[:W] - write VAL at ADDR after that frame")
    a = ap.parse_args()

    rom = open(a.rom, "rb").read()
    dis = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    core = mgba.core.load_path(a.rom)
    if core is None:
        raise SystemExit("mGBA could not load %s" % a.rom)
    core.reset()

    def poke(addr, val, width):  # reaches VRAM/SRAM too, unlike mgba_env.poke
        seg_info = segment_for(addr)
        if seg_info is None:
            raise SystemExit("no segment for %08X" % addr)
        n, base = seg_info
        seg = getattr(core.memory, n)
        getattr(seg, "u%d" % (width * 8))[(addr - base) // width] = val
    pokes = parse_pokes(a.poke)
    hits = [0]
    per_pc = collections.Counter()
    per_addr = collections.Counter()

    def entered(dbg, reason, info):
        pc = core.cpu.pc                      # FULL, unmasked (ramwp masks; that lost the ROM seg)
        lr = core.cpu.gprs[14]
        per_pc[pc] += 1
        per_addr[info.address] += 1
        hits[0] += 1
        if hits[0] > a.max:
            return
        g = core.cpu.gprs
        print("HIT %-4d f=%-6d pc=%08X lr=%08X addr=%08X old=%08X new=%08X access=%d"
              % (hits[0], core.frame_counter, pc, lr, info.address,
                 info.type.wp.oldValue, info.type.wp.newValue, info.type.wp.accessType),
              flush=True)
        print("      " + " ".join("%s=%08X" % (n, g[k]) for k, n in enumerate(NAMES)),
              flush=True)
        io = core.memory.io.u32
        base = (0x040000B0 - 0x04000000) // 4  # u32 index of DMA0 SA (io.u32 is byte//4-indexed)
        print("      dma " + " ".join("%08X" % io[base + k] for k in range(12)),
              flush=True)
        addr2 = pc & ~1
        if 0x08000000 <= addr2 < 0x08000000 + len(rom):
            off = addr2 - 0x08000000
            lo = max(0, off - 16)
            for ins in dis.disasm(rom[lo:off + 4], 0x08000000 + lo):
                mark = ">>" if ins.address == addr2 else "  "
                print("        %s %08X  %s %s" % (mark, ins.address, ins.mnemonic, ins.op_str),
                      flush=True)
        else:
            print("        (pc not in ROM - RAM/BIOS)", flush=True)

    cb = ffi.callback("void (struct mDebugger*, enum mDebuggerEntryReason,"
                      " struct mDebuggerEntryInfo*)", entered)
    dbg = ffi.new("struct mDebugger *")
    dbg.core = core._core
    dbg.type = lib.DEBUGGER_CUSTOM
    lib.mDebuggerAttach(dbg, core._core)
    dbg.entered = cb
    keep = []

    if (a.addr is None) == (a.range is None):
        raise SystemExit("give exactly one of --addr / --range")
    if a.range:
        addrs = parse_range(a.range)
    else:
        addrs = [a.addr]
    armed = [False]

    frame = 0
    for span, keys in plan_of(a.route):
        if frame >= a.frames:
            break
        mask = 0
        for k in keys.split("|"):
            if k in KEYS:
                mask |= 1 << getattr(core, KEYS[k])
        for _ in range(span):
            if frame >= a.frames:
                break
            if frame == a.frm and not armed[0]:
                for ad in addrs:
                    wp = ffi.new("struct mWatchpoint *")
                    wp.address = ad
                    wp.segment = -1
                    wp.type = TYPES[a.type]
                    wp.condition = ffi.NULL
                    dbg.platform.setWatchpoint(dbg.platform, wp)
                    keep.append(wp)
                armed[0] = True
                print("armed %d %s watchpoint(s) from 0x%08X at frame %d"
                      % (len(addrs), a.type, addrs[0], frame), flush=True)
            core.set_keys(raw=mask)
            core.run_frame()
            for f0, ad, val, w in pokes:
                if f0 == frame:
                    poke(ad, val, w)
                    print("poke %08X = %0*X at f=%d" % (ad, w * 2, val, frame), flush=True)
            frame += 1
        core.set_keys(raw=0)
    print("ran %d frames, %d hits (%s)" % (frame, hits[0], a.type))
    for ad, n in sorted(per_addr.items()):
        print("  addr %08X x%d" % (ad, n))
    for pc, n in per_pc.most_common(12):
        ins = next(dis.disasm(rom[max(0, (pc & ~1) - 0x08000000):max(0, (pc & ~1) - 0x08000000 + 2)],
                              max(0, (pc & ~1) - 0x08000000)), None) if \
            0x08000000 <= pc < 0x08000000 + len(rom) else None
        print("  %s pc %08X x%-4d prev: %s" % (
            a.type, pc, n, "%s %s" % (ins.mnemonic, ins.op_str) if ins else "?"))


if __name__ == "__main__":
    main()
