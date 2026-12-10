#!/usr/bin/env python3
"""tsvverify.py - byte-exact check of a patches/gfx_*.tsv stage against two ROMs.

    python3 -X utf8 tools/tsvverify.py patches/gfx_dlgnames.tsv [--rom ROM]

Without --rom: every row's old_hex must match the base JP ROM (the pre-patch image the
stage is applied to). With --rom: every row's new_hex must match that ROM (the post-
patch image), proving a scratch/build carries the stage byte-for-byte.
"""
from __future__ import annotations

import argparse
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(REPO, "rom", "Hikaru no Go (Japan).gba")


def rows(path):
    with open(path, encoding="utf-8") as fh:
        return [r.rstrip("\n").split("\t") for r in fh
                if r.strip() and not r.startswith("#")]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("tsv")
    ap.add_argument("--rom", help="post-patch ROM whose bytes must equal new_hex")
    a = ap.parse_args(argv)
    base = open(BASE, "rb").read() if os.path.exists(BASE) else None
    rom = open(a.rom, "rb").read() if a.rom else None
    bad = []
    for off, old, new in rows(a.tsv):
        o = int(off)
        n = len(old) // 2
        if base and base[o:o + n].hex() != old:
            bad.append("offset %d: base has %s, row says %s"
                       % (o, base[o:o + n].hex(), old))
        if rom and rom[o:o + n].hex() != new:
            bad.append("offset %d: rom has %s, row says %s"
                       % (o, rom[o:o + n].hex(), new))
    for line in bad:
        print("MISMATCH", line)
    if bad:
        return 1
    print("%s: %d rows verified%s" % (a.tsv, len(rows(a.tsv)),
                                      " against %s" % a.rom if a.rom else " against base"))
    return 0


if __name__ == "__main__":
    sys.exit(main())