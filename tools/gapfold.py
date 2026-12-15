"""Fold gap rows (xml records the shipped corpus never carried) into a corpus TSV.

retrans_gap.py finds records whose JP text matches no corpus jp column. The old
fold (retrans_merge.py --gap) appended them with off = JP-ROM address,
max_len = len(jp) and ptr = the xml pointer-table slot. That row shape is wrong
twice over: the JP address is stale in the built ROM wherever an earlier pass
expanded or repointed the record (an in-place write then clobbers a neighbour's
slot), and the xml slot is not always the live pointer cell (earlier passes
repointed some records away from it, and some records are referenced from
other cells).

This tool writes the row shape text2.py insert honours for a record whose old
home may be stale:

  off      the record's JP-ROM address (provenance only)
  max_len  0, so insert always takes the repoint path and places en in the
           free area instead of writing at the stale address
  ptrs     the live pointer cells, discovered by scanning the built ROM for
           0x08000000+off. A gap row whose scan finds nothing is NOT a gap:
           an earlier pass repointed the record, so its live home already holds
           an English string (a corpus row or the v0.3 patch) and the batch's
           en is a stale pass-through - the row is dropped.
  jp       the record's bytes in the BASE JP ROM, cp932-decoded: not the built
           ROM (v0.3 translated many records in place, so the built address
           holds EN) and not the batch's xml variant, which can drop trailing
           punctuation (0x2d5800 loses its 。). tbl_validate gates the jp
           column against the base ROM.

Rows whose off collides with compliance.tsv are dropped: that record is
already translated and gated by the compliance stage, and a second owner would
declare the record twice.

Usage: python3 tools/gapfold.py --rom ROM --base BASE --gapout G --corpus C
             [--compliance K] [--dry]
  --rom      built ROM (the scan target: live pointer cells)
  --base     base JP ROM (the jp column's source: the untouched JP string)
  --gapout   RT output (addr, en_new), order of the retrans_gap.py batch
"""
import argparse
import os
import struct
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))


def read_cols(path, n):
    rows = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("#") or not line.strip():
                continue
            fields = line.rstrip("\n").split("\t")
            if len(fields) != n:
                raise SystemExit("%s: expected %d columns, got %r" % (path, n, fields))
            rows.append(fields)
    return rows


def live_cells(rom, off):
    """Pointer cells in the built ROM whose value is 0x08000000+off."""
    target = struct.pack("<I", 0x08000000 + off)
    cells = []
    i = rom.find(target)
    while i != -1:
        cells.append(i)
        i = rom.find(target, i + 1)
    return cells




def string_at(rom, addr):
    """The NUL-terminated record bytes at addr (None past EOF)."""
    end = rom.find(b"\x00", addr)
    if end == -1:
        raise SystemExit("0x%x: no NUL terminator in the ROM" % addr)
    return rom[addr:end]


def live_jp(rom, addr):
    """The NUL-terminated record bytes at addr, cp932-decoded."""
    try:
        return string_at(rom, addr).decode("cp932")
    except UnicodeDecodeError:
        raise SystemExit("0x%x: live string is not cp932" % addr)


def gap_rows(rom, base, gapout, compliance=()):
    """Yield (row_fields, note) for every gapout addr; note is "" when kept."""
    colliding = {int(f[0], 16) for f in read_cols(compliance, 5)} if compliance else set()
    for f in read_cols(gapout, 2):
        addr = int(f[0], 16)
        if addr in colliding:
            yield None, "collision: compliance.tsv already owns 0x%x" % addr
            continue
        cells = live_cells(rom, addr)
        if not cells:
            yield None, "not a gap: record 0x%x repointed by an earlier pass" % addr
            continue
        jp = live_jp(base, addr)
        note = ""
        ptrs = " ".join("0x%x" % c for c in cells)
        yield [f[0], "0", jp, f[1], ptrs], note
    return


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--rom", required=True)
    ap.add_argument("--base", required=True)
    ap.add_argument("--gapout", required=True)
    ap.add_argument("--corpus", required=True)
    ap.add_argument("--compliance")
    ap.add_argument("--dry", action="store_true")
    args = ap.parse_args(argv)

    rom = open(args.rom, "rb").read()
    base = open(args.base, "rb").read()
    rows, dropped = [], 0
    for row, note in gap_rows(rom, base, args.gapout, args.compliance):
        if row is None:
            dropped += 1
            print("drop %s" % note)
            continue
        rows.append(row)
    if not args.dry:
        with open(args.corpus, "a", encoding="utf-8") as fh:
            for row in rows:
                fh.write("\t".join(row) + "\n")
    print("appended %d gap rows, dropped %d%s" % (len(rows), dropped, " (dry-run)" if args.dry else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())