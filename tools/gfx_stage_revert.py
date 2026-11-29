#!/usr/bin/env python3
"""Undo gfx stage TSVs from a ROM: put every row's OLD column back.

A stage TSV's rows are the answer to a painter run, so re-deriving them means running the
painter against the image the stage *starts from*, not against the build. This tool makes
that image, which is also what the link-stage test paints from.

    python3 tools/gfx_stage_revert.py "build/Hikaru no Go (English).gba" \
        --tsv patches/gfx_linkmsg.tsv --tsv patches/gfx_linkstartable.tsv \
        --out work/gfx/p84/pre.gba
"""
import argparse
import sys


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("rom")
    ap.add_argument("--tsv", action="append", required=True, dest="tsvs")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    rom = bytearray(open(a.rom, "rb").read())
    for tsv in a.tsvs:
        for ln in open(tsv, newline="", encoding="utf-8"):
            if ln.startswith("#") or not ln.strip():
                continue
            off, old = ln.rstrip("\n").split("\t")[:2]
            rom[int(off):int(off) + len(bytes.fromhex(old))] = bytes.fromhex(old)
    open(a.out, "wb").write(bytes(rom))
    print("reverted %d rows -> %s" % (sum(
        1 for t in a.tsvs for l in open(t, encoding="utf-8")
        if not l.startswith("#") and l.strip()), a.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
