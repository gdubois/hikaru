#!/usr/bin/env python3
"""mgba_sav.py - patch an SRAM save file so a cold run starts from chosen stats.

  python3 tools/mgba_sav.py BASE.sav --set ADDR:VAL [-w 2] [--out OUT.sav]

BASE.sav is a save written by `tools/mgba_run.py --sav FILE` (raw SRAM, 32767 B for
this ROM). ADDR is a byte offset in that file; VAL is decimal/hex. -w picks the field
width (1/2/4, default 2 = little-endian u16). Multiple --set flags are applied in order.
The file keeps its size; offsets past the end are an error.

Known fields on this ROM (offsets in the raw SRAM dump, found by diffing a 0-win dump
against a dump after one recorded win - see docs/re/graphics.md "Rank-up banner"):
  0x00105  1 B  checksum/label byte for the block that holds the stats (0xD6 fresh,
               0x83 after one game; the game rewrites it when it saves)
  0x00121  2 B  rank points - +77 after one 9x9 resignation win, written whether or not
               the kifu was saved (0x0012C only moves when the kifu IS saved)
  0x00284  4 B profile checksum, 0x00288 1 B "a game has been played" flag
  0x01600      kifu record body (only written by the 棋譜保存 button)
"""
import argparse
import os
import sys


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("base", help="save file to read (raw SRAM)")
    ap.add_argument("--set", action="append", default=[], metavar="ADDR:VAL",
                    help="byte offset:value to write (repeatable)")
    ap.add_argument("-w", "--width", type=int, default=2, choices=(1, 2, 4),
                    help="field width in bytes (default 2)")
    ap.add_argument("--out", help="output path (default: overwrite BASE)")
    a = ap.parse_args(argv)

    buf = bytearray(open(a.base, "rb").read())
    for spec in a.set:
        off, val = spec.rsplit(":", 1)
        off, val = int(off, 0), int(val, 0)
        if not 0 <= off <= len(buf) - a.width:
            sys.exit(f"{spec}: offset+width past end of save ({len(buf)} B)")
        before = int.from_bytes(buf[off:off + a.width], "little")
        buf[off:off + a.width] = val.to_bytes(a.width, "little")
        print(f"set {off:#07x}: {before} -> {val} ({a.width} B)")
    out = a.out or a.base
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    open(out, "wb").write(buf)
    print(f"{out}: {len(buf)} B")


if __name__ == "__main__":
    main(sys.argv[1:])
