#!/usr/bin/env python3
"""Fold chained stage rows into one row per offset.

Stage rows may not claim the same ROM bytes twice (tests/test_gfx_stagescan.py),
but an agent fixing a row an earlier pass already rewrote appends a chain row at
the same offset. This folds each group to `old` of the first row (the JP-side
bytes, which must match the base ROM) and `new` of the last (the built bytes,
which must match the built ROM). Usage: gfx_unchain.py ROM BUILT TABLE...
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "shared", "tools"))


def read_rows(path):
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    head = [l for l in lines if not l.strip() or l.startswith("#")]
    rows = [l.split("\t") for l in lines if l.strip() and not l.startswith("#")]
    return head, rows


def fold(rows):
    """[(offset, old, new)] in file order, chains folded; asserts JP/built sides."""
    order, first, last = [], {}, {}
    for off, old, new in rows:
        if off not in first:
            order.append(off)
            first[off] = old
        last[off] = new
    return [(off, first[off], last[off]) for off in order]


def main(argv):
    rom, built, *tables = argv[1:]
    with open(rom, "rb") as fh:
        rom_b = fh.read()
    with open(built, "rb") as fh:
        built_b = fh.read()
    for table in tables:
        head, rows = read_rows(table)
        folded = fold(rows)
        for off, old, new in folded:
            n = len(bytes.fromhex(old))
            assert rom_b[int(off):int(off) + n] == bytes.fromhex(old), f"{table}: {off} old side drifts from the JP ROM"
            assert built_b[int(off):int(off) + n] == bytes.fromhex(new), f"{table}: {off} new side drifts from the built ROM"
        body = ["\t".join(r) for r in folded]
        with open(table, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(head + body) + "\n")
        print(f"{table}: {len(rows)} rows -> {len(folded)}")


if __name__ == "__main__":
    main(sys.argv)