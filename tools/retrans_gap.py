"""Sweep the upstream v0.3 xml for JP strings the shipped corpus never picked up.

The v0.3 text patch translated every `<text pointer="...">` record in the upstream
`hikago.xml`, but our own extraction (text/script.tsv + untranslated.tsv +
compliance.tsv) missed some records - tutorial and rules prose among them - so they
ship as v0.3 English while everything else is retranslated. This tool joins the xml
records against the corpus on the decoded JP string (addresses differ: the xml
points at pointer-table slots, our TSVs record the repointed string offsets) and
emits the gap as a retranslation batch TSV (`addr<TAB>jp<TAB>en_current`, where
en_current is the v0.3 English the xml carries).

Usage:
    python3 tools/retrans_gap.py ROM --xml docs/re/hikago/hikago.xml \
        --corpus text/script.tsv --corpus text/untranslated.tsv \
        --corpus text/compliance.tsv --out work/retrans/batches/b11.tsv

Only the JP column of the corpus TSVs is read (column `--jp-col`, default 2:
addr, len, jp, en, ptr). Comment lines (`#`) and blank lines are skipped.
"""
import argparse
import html
import re
import struct
import sys

TEXT_RE = re.compile(r'<text pointer="([0-9a-fA-F]+)">(.*?)</text>', re.S)


def xml_records(rom: bytes, xml_path: str):
    """Yield (string_offset, slot, jp, en) for every xml record whose JP decodes.

    slot = the xml pointer-table address the record's ptr was read from; the
    merge fold writes it as the ptr column of an appended corpus row."""
    xml = open(xml_path, encoding="utf-8-sig").read()
    for m in TEXT_RE.finditer(xml):
        slot = int(m.group(1), 16)
        if slot + 4 > len(rom):
            continue
        (ptr,) = struct.unpack("<I", rom[slot:slot + 4])
        so = ptr - 0x08000000
        if not 0 <= so < len(rom):
            continue
        raw = rom[so:so + 64].split(b"\x00")[0]
        try:
            jp = raw.decode("cp932")  # cp932, never shift_jis: tests/test_no_shift_jis.py
        except UnicodeDecodeError:
            continue
        yield so, slot, jp, html.unescape(m.group(2))


def corpus_jp(corpus_paths, jp_col: int):
    jp = set()
    for path in corpus_paths:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("#") or not line.strip():
                    continue
                fields = line.rstrip("\n").split("\t")
                if len(fields) > jp_col and fields[jp_col].strip():
                    jp.add(fields[jp_col].strip())
    return jp


def gap_rows(rom: bytes, xml_path: str, corpus_paths, jp_col: int = 2, with_slot: bool = False):
    """Gap rows in xml order, deduplicated by string offset.

    (addr, jp, en), or with with_slot: (addr, jp, en, slot) - the slot column
    feeds tools/retrans_merge.py --gap, which needs the ptr to append rows."""
    covered = corpus_jp(corpus_paths, jp_col)
    seen = set()
    rows = []
    for so, slot, jp, en in xml_records(rom, xml_path):
        if jp in covered or so in seen:
            continue
        seen.add(so)
        row = ("0x%x" % so, jp, en)
        rows.append(row + ("0x%x" % slot,) if with_slot else row)
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("rom")
    ap.add_argument("--xml", required=True)
    ap.add_argument("--corpus", action="append", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--jp-col", type=int, default=2)
    ap.add_argument("--with-slot", action="store_true",
                    help="emit a fourth column: the xml pointer slot, for retrans_merge --gap")
    args = ap.parse_args(argv)

    rom = open(args.rom, "rb").read()
    rows = gap_rows(rom, args.xml, args.corpus, args.jp_col, args.with_slot)
    with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
        for row in rows:
            fh.write("\t".join(row) + "\n")
    print("%d gap rows -> %s" % (len(rows), args.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())