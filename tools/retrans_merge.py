"""Fold retranslation batches into the shipped corpus TSVs.

Two mechanisms, because the batches come in two kinds:

- Corpus rows (b01-b10): the addr already exists in one of the corpus TSVs
  (script / untranslated / compliance, 5 columns: addr, len, jp, en, ptr).
  The batch's en_new replaces the en column in place; every other column is
  untouched, so build.py's `text2.py insert` keeps repointing through the same
  ptr and the fitting ladder keeps measuring the same jp.
- Gap rows (b11): discovered by tools/retrans_gap.py as xml records the corpus
  never carried, so no row exists to edit. Each gap row is APPENDED to the
  first corpus as a fresh 5-column row (addr, len=jp byte length in cp932, jp,
  en_new, ptr=the xml pointer slot) so `text2.py insert` writes it like any
  other row. The slot is read from the gap batch's fourth column
  (addr, jp, en_current, slot), emitted by retrans_gap.py --with-slot.

Any addr that is missing, duplicated across batches, or duplicated inside the
corpus is a hard error: a silently skipped row ships the v0.3 English next to
retranslated lines, which is the exact inconsistency the pass exists to remove.

Usage:
    python3 -X utf8 tools/retrans_merge.py \
        --corpus text/script.tsv --corpus text/untranslated.tsv \
        --corpus text/compliance.tsv \
        work/retrans/out/b01.tsv work/retrans/out/b02.tsv [--dry-run]
    # plus the gap fold:
        --gap work/retrans/batches/b11_full.tsv work/retrans/out/b11.tsv
"""
import argparse
import sys

NCOL = 5
EN_COL = 3


def read_corpus(path):
    """(raw_text, [(lineno, fields), ...]) for the 5-column data rows."""
    raw = open(path, encoding="utf-8").read()
    rows = []
    for i, line in enumerate(raw.split("\n")):
        if not line.strip() or line.startswith("#"):
            continue
        fields = line.split("\t")
        if len(fields) != NCOL:
            raise SystemExit("%s line %d: %d columns, expected %d" % (path, i + 1, len(fields), NCOL))
        rows.append((i, fields))
    return raw, rows


def read_batch(path, ncol):
    out = []
    for i, line in enumerate(open(path, encoding="utf-8").read().split("\n")):
        if not line.strip():
            continue
        fields = line.split("\t")
        if len(fields) != ncol:
            raise SystemExit("%s line %d: %d columns, expected %d" % (path, i + 1, len(fields), ncol))
        out.append(fields)
    return out


def fold_corpora(corpus_paths, batch_paths, dry=False):
    """Replace the en column of every corpus row a batch addresses."""
    raws = {p: read_corpus(p) for p in corpus_paths}
    where = {}  # addr -> (path, lineno)
    for p, (_, rows) in raws.items():
        for lineno, fields in rows:
            if fields[0] in where:
                raise SystemExit("addr %s in both %s and %s" % (fields[0], where[fields[0]][0], p))
            where[fields[0]] = (p, lineno)
    applied = 0
    seen = {}
    for b in batch_paths:
        for fields in read_batch(b, 2):
            addr, en_new = fields
            if "\t" in en_new:
                raise SystemExit("%s: %s en_new contains a tab" % (b, addr))
            if addr in seen:
                raise SystemExit("addr %s in two batches (%s, %s)" % (addr, seen[addr], b))
            seen[addr] = b
            if addr not in where:
                raise SystemExit("%s: addr %s not in any corpus" % (b, addr))
            applied += 1
    # second pass: write (single pass above validated everything)
    for b in batch_paths:
        for fields in read_batch(b, 2):
            addr, en_new = fields
            p, lineno = where[addr]
            raw, rows = raws[p]
            for i, f in rows:
                if i == lineno:
                    f[EN_COL] = en_new
    if not dry:
        for p, (raw, rows) in raws.items():
            write_corpus(p, raw, rows)
    return applied


def write_corpus(path, raw, rows):
    trailing = raw.endswith("\n")
    lines = raw.split("\n")
    if trailing:
        lines = lines[:-1]
    for lineno, fields in rows:
        lines[lineno] = "\t".join(fields)
    out = "\n".join(lines)
    if trailing:
        out += "\n"
    open(path, "w", encoding="utf-8", newline="\n").write(out)


def fold_gap(corpus_path, gap_batch, gap_out, dry=False):
    """Append gap rows (addr, len, jp, en_new, ptr=slot) to the corpus."""
    raw, rows = read_corpus(corpus_path)
    have = {f[0] for _, f in rows}
    slots = {f[0]: (f[1], f[3]) for f in read_batch(gap_batch, 4)}  # addr -> (jp, slot)
    added = []
    for fields in read_batch(gap_out, 2):
        addr, en_new = fields
        if addr not in slots:
            raise SystemExit("%s: gap addr %s not in gap batch %s" % (gap_out, addr, gap_batch))
        if addr in have:
            raise SystemExit("gap addr %s already a corpus row in %s" % (addr, corpus_path))
        jp, slot = slots[addr]
        added.append([addr, str(len(jp.encode("cp932"))), jp, en_new, slot])
        have.add(addr)
    if not dry:
        trailing = raw.endswith("\n")
        lines = raw.split("\n")
        if trailing:
            lines = lines[:-1]
        lines.extend("\t".join(f) for f in added)
        out = "\n".join(lines)
        if trailing:
            out += "\n"
        open(corpus_path, "w", encoding="utf-8", newline="\n").write(out)
    return len(added)


def main(argv):
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("--corpus", action="append", required=True)
    ap.add_argument("--gap", nargs=2, metavar=("BATCH", "OUT"), help="gap batch (4 cols) + gap out (2 cols)")
    ap.add_argument("batches", nargs="*")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    dry = args.dry_run
    n = fold_corpora(args.corpus, args.batches, dry) if args.batches else 0
    g = fold_gap(args.corpus[0], args.gap[0], args.gap[1], dry) if args.gap else 0
    print("replaced %d corpus en rows, appended %d gap rows%s" % (n, g, " (dry-run)" if dry else ""))
    return 0


if __name__ == "__main__":
    main(sys.argv[1:])