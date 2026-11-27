#!/usr/bin/env python3
"""Name-entry scene probes: log EWRAM stores to the mode fields, or the
interpreter's op stream, from the scene-init frame of a boot route.

    python3 tools/nameentry_probe.py stores ROUTE ROM [--to-frame N]
    python3 tools/nameentry_probe.py chain  ROUTE ROM [--to-frame N]

`stores` single-steps one frame and prints every write to the scene-block
mode fields (wram 0xD1D6/0xD1D8) with the executing instruction.
`chain` logs the interpreter's script-PC (wram 0xCF78) transitions and every
handler jump (pc 0x0802206A) so the op->handler order is visible.
"""
import argparse
import os
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(TOOLS, "shared", "tools"))
sys.path.insert(0, TOOLS)
from mgba_env import ensure_env  # noqa: E402

ensure_env()  # sys.path + the LD_PRELOAD re-exec; must precede the bindings
from mgba import log as _log  # noqa: E402

_log.silence()
import mgba.core  # noqa: E402
from capstone import CS_ARCH_ARM, CS_MODE_THUMB, Cs  # noqa: E402

from mgba_run import KEYS, plan_of  # noqa: E402

MODE = (0xD1D6, 0xD1D8)  # u16 pair: panel id, mode


def boot_to(route, rom, to_frame):
    core = mgba.core.load_path(rom)
    core.reset()
    n = 0
    for span, keys in plan_of(route):
        mask = 0
        for k in keys.split("|"):
            if k in KEYS:
                mask |= 1 << getattr(core, KEYS[k])
        for _ in range(span):
            core.set_keys(raw=mask)
            if n == to_frame:
                return core, n
            core.run_frame()
            n += 1
    return core, n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("stores", "chain"))
    ap.add_argument("route")
    ap.add_argument("rom")
    ap.add_argument("--to-frame", type=int, default=4570)
    a = ap.parse_args()
    rom = open(a.rom, "rb").read()
    dis = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    core, n = boot_to(a.route, a.rom, a.to_frame)
    w = core.memory.wram.u8
    print("at frame %d start, pc %06X" % (n, core.cpu.pc & 0xFFFFFF), flush=True)

    def val(off):
        return w[off] | (w[off + 1] << 8)

    if a.mode == "stores":
        prev = {o: val(o) for o in MODE}
        lastpc = core.cpu.pc & 0xFFFFFF
        for step in range(400000):
            core.step()
            pc = core.cpu.pc & 0xFFFFFF
            for o in MODE:
                v = val(o)
                if v != prev[o]:
                    ins = next(dis.disasm(rom[lastpc:lastpc + 4], lastpc), None)
                    print("D%04X %d -> %d by %06X: %s"
                          % (o, prev[o], v, lastpc,
                             "%s %s" % (ins.mnemonic, ins.op_str) if ins else "?"), flush=True)
                    prev[o] = v
            lastpc = pc
    else:
        def spc():
            return w[0xCF78] | (w[0xCF79] << 8) | (w[0xCF7A] << 16) | (w[0xCF7B] << 24)

        prev = spc()
        for step in range(400000):
            core.step()
            pc = core.cpu.pc & 0xFFFFFF
            if pc == 0x02206A:
                g = core.cpu.gprs
                print(step, "jump-> %08X" % (g[0] & 0xFFFFFFFF), flush=True)
            c = spc()
            if c != prev:
                print(step, "script pc %08X" % c, flush=True)
                prev = c
    print("done", step)


if __name__ == "__main__":
    main()
