"""Step the CPU from a frame boundary until an EWRAM ring window changes; report the writer.

vram_step.py watches VRAM; the settled collapse re-renders glyph rows into
EWRAM rings (0x0200E2xx tile ring, 0x02005F98 record ring) that loop1/loop3
then DMA to VRAM, so VRAM windows cannot name the writer that touched a ring
at settle. This steps instruction by instruction from --from, compares whole
ring windows every step, and on the first change prints pc/lr/GPRs plus the
signed record index of r4 against --recbase (default 0x02005FD8, the pool
word the record writer itself reads at 0x08072670).

    python3 tools/ewram_step.py --rom work/gfx/p191/scratch.gba \
        --route tools/routes/repro_erase.txt --from 5326 --events 12

The obvious approach (a watchpoint over the ring) does not exist in this
core: mGBA watchpoints here cover SRAM/IWRAM only, and the EWRAM ring stage
is invisible to them - hence the poll-per-step window compare below. The
pure helpers (changed_windows, rec_index) are importable without the
bindings so pytest can pin their arithmetic (tests/test_ewram_step.py).
"""
from __future__ import annotations
import argparse
import os
import sys

import _boot  # noqa: F401

WINS = [(0x0200E500, 0x0200E580), (0x0200E200, 0x0200E280),
        (0x02005F98, 0x02006018)]
NAMES = "r0 r1 r2 r3 r4 r5 r6 r7 r8 r9 sl fp ip sp lr pc".split()
DEFAULT_REC_BASE = 0x02005FD8


def changed_windows(prev, cur):
    """Window indices whose bytes differ between two snapshots; [] if none."""
    return [i for i, (a, b) in enumerate(zip(prev, cur)) if a != b]


def rec_index(addr, base=DEFAULT_REC_BASE, rec_size=8):
    """Signed record index of addr relative to base.

    Python ints do not wrap: a record below the base reads negative, where a
    Thumb cmp would wrap it huge and misroute it - the pass-197 gate failure.
    """
    return (addr - base) // rec_size


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rom", default=os.path.join("work", "gfx", "p191", "scratch.gba"))
    ap.add_argument("--route", default=os.path.join("tools", "routes", "repro_erase.txt"))
    ap.add_argument("--from", dest="start", type=int, default=5326)
    ap.add_argument("--max-steps", type=int, default=200000)
    ap.add_argument("--events", type=int, default=12)
    ap.add_argument("--recbase", type=lambda s: int(s, 0), default=DEFAULT_REC_BASE)
    a = ap.parse_args()
    from mgba_env import ensure_env, plan_of, KEYS
    ensure_env()
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB  # noqa: E402
    from mgba import log as _log  # noqa: E402
    import mgba.core  # noqa: E402
    from mgba._pylib import ffi  # noqa: E402
    _log.silence()

    def run_to(route, rom_path, to_frame):
        core = mgba.core.load_path(rom_path)
        core.reset()
        n = 0
        for span, keys in plan_of(route):
            for _ in range(span):
                if n >= to_frame:
                    return core, n
                mask = 0
                for k in keys.split("|"):
                    if k in KEYS:
                        mask |= 1 << getattr(core, KEYS[k])
                core.set_keys(raw=mask)
                core.run_frame()
                n += 1
            core.set_keys(raw=0)
        return core, n

    rom = open(a.rom, "rb").read()
    dis = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    core, n = run_to(a.route, a.rom, a.start)
    assert n == a.start, (n, a.start)
    br = core.memory.wram.u32._bus_read
    bc = core.memory.wram.u32._core

    def snap():
        return [bytes(b"".join(
            int(ffi.cast("uint32_t", br(bc, x))).to_bytes(4, "little")
            for x in range(lo, hi, 4))) for lo, hi in WINS]

    prev = snap()
    cpu = core.cpu
    events = 0
    hist = []
    for i in range(a.max_steps):
        core.step()
        pc = cpu.pc & 0xFFFFFF
        if len(hist) < 256:
            hist.append(pc)
        elif hist[-1] != pc:
            hist = hist[-64:] + [pc]
        cur = snap()
        hits = changed_windows(prev, cur)
        if hits:
            g = cpu.gprs
            regs = {nm: g[k] & 0xFFFFFFFF for k, nm in enumerate(NAMES)}
            ins = next(dis.disasm(rom[pc:pc + 8], pc), None)
            mn = "%s %s" % (ins.mnemonic, ins.op_str) if ins else "?"
            print("step %d win%d [%08X] rec%+d pc=%08X lr=%08X | %s | %s" %
                  (i, hits[0], WINS[hits[0]][0], rec_index(regs["r4"], a.recbase),
                   pc, regs["lr"], mn,
                   " ".join("%s=%08X" % (k, regs[k]) for k in NAMES[:9])))
            print("  before: %s" % prev[hits[0]][:64].hex(" "))
            print("  after : %s" % cur[hits[0]][:64].hex(" "))
            seen, uniq = set(), []
            for p in reversed(hist):
                if p not in seen:
                    seen.add(p)
                    uniq.append("%08X" % p)
            print("  recent: %s" % " ".join(uniq[:16]))
            events += 1
            if events >= a.events:
                break
        prev = cur
    print("done %d events in steps" % events)


if __name__ == "__main__":
    main()