#!/usr/bin/env python3
"""Pass 143 lead (1): build a scratch copy of a ROM with a named subset of the parked
keypad code edits (tools/gfx_nameentry8.py CODE_EDITS) applied.

The full parked set freezes the scene at the first name commit (state word 0xB144 stuck
at 4, frame counter 0xB14C stuck); the freeze isolates to the code window, not the row
table. This tool cuts the code edits into the groups bisected below so each run carries
one hypothesis:

  CAP  slot caps        0x1AC82 cmp #3->#7, 0x1AC8C cmp #4->#8
  LIT  backspace literal 0x1AA9C filler 0x8140 -> 0x20
  WR   writer geometry  stride-1 write at 0x1AD6C/0x1AD70 + hi-byte store nop 0x1AD74
  PAD  pad loop         filler movs/nops 0x1AD7C-0x1AD80, stride-1 pad 0x1AD90-0x1AD94
  VAL  validator        byte step + filler test + pair-tail nops 0x1ADAE-0x1ADC2
  WR_A/WR_B, PAD_A/PAD_B  the halves of WR and PAD, for the second bisect step

Old bytes are drift-checked against the target ROM before anything is written, so a
scratch that silently applied to the wrong image fails loudly instead of bisecting noise.

Usage: python3 -X utf8 tools/gfx_nameentry8_scratch.py --groups WR_A,PAD_B
       [--rom PATH] [--out PATH]
       (rom defaults to the JP base; the code window is identical on the build)
"""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from gfx_nameentry8 import CODE_EDITS  # noqa: E402

GROUPS = {
    "CAP": (0x1AC82, 0x1AC8C),
    "LIT": (0x1AA9C,),
    "WR": (0x1AD6C, 0x1AD70, 0x1AD74),
    "PAD": (0x1AD7C, 0x1AD7E, 0x1AD80, 0x1AD90, 0x1AD92, 0x1AD94),
    "VAL": (0x1ADAE, 0x1ADBC, 0x1ADC0, 0x1ADC2),
    "WR_A": (0x1AD6C, 0x1AD70),
    "WR_B": (0x1AD74,),
    "PAD_A": (0x1AD7C, 0x1AD7E, 0x1AD80),
    "PAD_B": (0x1AD90, 0x1AD92, 0x1AD94),
    # second bisect step: the three PAD_A filler edits one at a time
    "PA_7C": (0x1AD7C,),
    "PA_7E": (0x1AD7E,),
    "PA_80": (0x1AD80,),
}


def build(rom_bytes, group_names):
    """Return the patched bytes with every named group's edits applied."""
    by_off = {off: (old, new) for off, old, new in CODE_EDITS}
    out = bytearray(rom_bytes)
    applied = 0
    for name in group_names:
        if name not in GROUPS:
            raise SystemExit("no such group: %s (have: %s)"
                             % (name, ", ".join(sorted(GROUPS))))
        for off in GROUPS[name]:
            old_hex, new_hex = by_off[off]
            old = bytes.fromhex(old_hex)
            got = bytes(out[off:off + len(old)])
            if got != old:
                raise SystemExit("0x%X: ROM has %s, expected %s (%s group)"
                                 % (off, got.hex(), old_hex, name))
            out[off:off + len(old)] = bytes.fromhex(new_hex)
            applied += 1
    return bytes(out), applied


def main(argv):
    rom_path = os.path.join(ROOT, "rom", "Hikaru no Go (Japan).gba")
    out_path = os.path.join(ROOT, "work", "gfx", "p143", "scr.gba")
    groups = ""
    args = list(argv)
    i = 0
    while i < len(args):
        if args[i] == "--rom":
            rom_path = args[i + 1]; i += 2
        elif args[i] == "--out":
            out_path = args[i + 1]; i += 2
        elif args[i] == "--groups":
            groups = args[i + 1]; i += 2
        else:
            raise SystemExit("unknown arg: %s" % args[i])
    if not os.path.exists(rom_path):
        raise SystemExit("no ROM at %s" % rom_path)
    names = [g for g in groups.split(",") if g]
    rom = open(rom_path, "rb").read()
    out, applied = build(rom, names)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    open(out_path, "wb").write(out)
    print("wrote %s (%d edits from groups: %s)" % (out_path, applied, groups or "none"))


if __name__ == "__main__":
    main(sys.argv[1:])