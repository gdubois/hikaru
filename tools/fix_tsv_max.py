"""One-off repair: the wave-2 refit inflated the max_len column of text/script.tsv
on rows whose retranslated en overflowed the record slot (e.g. 0x272ded 65 -> 105).

extract() measures max_len as the bytes from the record start to the first non-zero
byte after it, so max_len can never exceed the distance to the next record. An
inflated max (wave-2 refit) makes text2.py insert write in place past the slot and
clobber the neighbouring record (gate: tests/test_scriptmap.py
test_max_column_matches_record_spacing).

Usage: python3 -X utf8 tools/fix_tsv_max.py [tsv]   (default text/script.tsv)
Rows are sorted by offset; a row whose neighbour is within 0x800 bytes (same
contiguous block) and whose max_len exceeds the neighbour distance is clamped to
it. A block's last row keeps its max (it may span trailing zero padding into the
next block).
"""
import sys

MAX_GAP = 0x800


def repair(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for ln in f:
            if ln.startswith("#") or not ln.strip():
                continue
            rows.append(ln.rstrip("\n").split("\t"))
    order = sorted(range(len(rows)), key=lambda i: int(rows[i][0], 16))
    fixed = 0
    for a, b in zip(order, order[1:]):
        off_a, off_b = int(rows[a][0], 16), int(rows[b][0], 16)
        sp = off_b - off_a
        if 0 < sp <= MAX_GAP and int(rows[a][1]) > sp:
            rows[a][1] = str(sp)
            fixed += 1
    with open(path, "w", encoding="utf-8", newline="") as f:
        for cols in rows:
            f.write("\t".join(cols) + "\n")
    print(f"fixed {fixed} rows in {path}")
    return fixed


if __name__ == "__main__":
    repair(sys.argv[1] if len(sys.argv) > 1 else "text/script.tsv")