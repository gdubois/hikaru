#!/usr/bin/env python3
"""Report stage-TSV rows whose `new` column painted face over a line tile.

Pass 88's plategrid recipe ("stray ink becomes tile face") misfired on ten
line tiles of the plate sheet and became the white ticks on the board grid
(pass 109): the `old` column carries the line-tile signature (the `34 31`
byte pair) and the `new` column does not. Usage:

    python3 tools/gfx_rowscan.py "rom/Hikaru no Go (Japan).gba" patches/gfx_plategrid.tsv

Exits non-zero while any row misfires, so it doubles as a gate against the
stage repainting line tiles.
"""
import sys

SIG = bytes.fromhex("3431")


def rows(path):
    for line in open(path, encoding="utf-8"):
        if not line.strip() or line.startswith("#"):
            continue
        off, old, new = line.rstrip("\n").split("\t")
        yield int(off), bytes.fromhex(old), bytes.fromhex(new)


def main():
    rom = open(sys.argv[1], "rb").read()
    bad = 0
    for off, old, new in rows(sys.argv[2]):
        if old == new or rom[off:off + len(old)] != old:
            continue
        if SIG in old and SIG not in new:
            bad += 1
            print("%#x loses the line signature" % off)
    print("%d misfires" % bad)
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)