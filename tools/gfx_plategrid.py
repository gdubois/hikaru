#!/usr/bin/env python3
"""Pass 87 follow-up: brighten the options plate grid strays out of the sheet.

The options background shows an 8 px grid whose lines measure (139,131,139) against the
plate face (180,172,180), plus stray dark marks at the panel's right edge (the "gray L").
All three are palette index 52 (8 bpp) inside the plate tile sheet `0x5E90C0-0x5EC080`
(verified by zeroing it on a scratch ROM and re-shooting: the grid and the strays vanish
together, the label art does not move). A blanket `52 -> face` rewrite also eats scattered
index-52 art at the sheet's right edge, so this tool rewrites **per tile**: every byte equal
to `--idx` becomes the tile's own majority non-idx byte, which keeps each tile's gradient
step and deletes the line/stray pixels with it. Tiles that are entirely idx get skipped.

    python3 tools/gfx_plategrid.py ROM out.tsv [--lo 0x5E90C0 --hi 0x5EC080 --idx 52]

Emits one stage row per touched tile (offset + 64 old bytes + 64 new bytes) in the
`patches/gfx_*.tsv` contract; `old_hex` is read from the ROM handed in, so run it on the
staged image (the sheet carries no stage rows of its own today - verified by decimal-range
scan of `patches/*.tsv` in pass 87).
"""
import sys
from collections import Counter

DEF_LO, DEF_HI, DEF_IDX = 0x5E90C0, 0x5EC080, 52


def rows(rom, lo, hi, idx):
    out = []
    for t in range(lo, hi, 64):
        old = rom[t:t + 64]
        if idx not in old:
            continue
        keep = old[:0] + b"".join(bytes([b]) for b in old if b != idx)
        if not keep:
            continue
        new = bytes(Counter(keep).most_common(1)[0][0] if b == idx else b for b in old)
        out.append("%d\t%s\t%s" % (t, old.hex(), new.hex()))
    return out


def main():
    rom = open(sys.argv[1], "rb").read()
    args = sys.argv[2:]
    out = args[0] if args else "work/plategrid.tsv"
    kw = {}
    i = 1
    while i < len(args):
        if args[i] == "--lo":
            kw["lo"] = int(args[i + 1], 0); i += 2
        elif args[i] == "--hi":
            kw["hi"] = int(args[i + 1], 0); i += 2
        elif args[i] == "--idx":
            kw["idx"] = int(args[i + 1], 0); i += 2
        else:
            raise SystemExit("unknown arg %s" % args[i])
    rr = rows(rom, kw.get("lo", DEF_LO), kw.get("hi", DEF_HI), kw.get("idx", DEF_IDX))
    open(out, "w").write("\n".join(rr) + "\n")
    print("%d tile rows -> %s" % (len(rr), out))


if __name__ == "__main__":
    main()