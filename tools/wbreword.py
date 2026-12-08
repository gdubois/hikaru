#!/usr/bin/env python3
"""wbreword.py - reword the queued W/B stone-shorthand rows to White/Black, rekeying
the ones that no longer fit in place into the ROM's free zone.

The wb queue (textreview.py): bare W/B where the glossary wants White/Black. Almost
none carry the field slack for the +4-byte reword, so they relocate - the pass
101/103 path: 4-byte-aligned destinations in the free zone, text2.py's in-place
write plus its RELOC_FLOOR pointer repair. The reword is mechanical: W -> White,
B -> Black on the token rule textreview.py reports, with a space when a digit
precedes the token ("1W" -> "1 White", the stone-count notation) and including the
score-format W after a slash ("B %d/W %d" -> "Black %d/White %d").

Selection: surface rows first (low-zone rows: chips, the win card, the record
panel), then whole templates most-shown first - a half-reworded template renders
two phrasings of one prompt on adjacent problems, so a template ships or it does
not. The free-zone budget (ROM end minus the last string) caps the total;
templates that no longer fit stay queued and are reported.

Skips, reported and never reworded:
  - jp 勝 rows: the W/L/D record header, W means wins, not White;
  - rows whose jp holds fullwidth A-Z: diagram point labels (Ｂ地点), not colors.

  python3 -X utf8 tools/wbreword.py           # dry run: print the plan
  python3 -X utf8 tools/wbreword.py --apply   # rewrite text/script.tsv
"""
import argparse
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TSV = os.path.join(ROOT, "text", "script.tsv")
ROM_END = 0x800000        # base cart size (rom.sha1); the free zone runs to here
SURFACE_ZONE = 0x100000   # col-0 below this: the chips / win-card / record rows
WB = re.compile(r"(?<![A-Za-z/])[BW](?![A-Za-z/])")     # queue rule (textreview.py)
WB_ALL = re.compile(r"(?<![A-Za-z])[BW](?![A-Za-z/])")  # substitution: also the score-format W after '/'
FW = re.compile(r"[\uFF21-\uFF3A\uFF41-\uFF5A]")        # fullwidth A-Z: diagram labels


def blen(s):
    return len(s.encode("cp932"))


def reword(en):
    def sub(m):
        word = "White" if m.group() == "W" else "Black"
        return (" " if m.start() and en[m.start() - 1].isdigit() else "") + word
    return WB_ALL.sub(sub, en)


def align4(x):
    return (x + 3) // 4 * 4


def load():
    rows = []
    for i, line in enumerate(open(TSV, encoding="utf-8")):
        if line.startswith("#") or not line.strip():
            continue
        p = line.rstrip("\n").split("\t")
        rows.append([i, int(p[0], 16), int(p[1]), p[2], p[3], p[4]])
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="rewrite text/script.tsv")
    ap.add_argument("--pool", action="store_true",
                    help="reword every queued row without rekeying: text2 insert "
                         "repoints the overflow copies into the extended region")
    a = ap.parse_args()
    rows = load()
    frontier = align4(max(off + blen(en) + 1 for _i, off, _ml, _jp, en, _p in rows))

    pool, skipped = [], []
    for r in rows:
        if not WB.search(r[4]):
            continue
        if r[3] == "勝":
            skipped.append((r[0], "record header: W = wins"))
        elif FW.search(r[3]):
            skipped.append((r[0], "diagram point label, not a color"))
        else:
            pool.append(r)

    templates = {}
    for r in pool:
        if r[1] >= SURFACE_ZONE:
            templates.setdefault(r[4], []).append(r)
    if a.pool:
        selected, tpl_ok, queued = list(pool), len(templates), 0
    else:
        surface = [r for r in pool if r[1] < SURFACE_ZONE]
        order = sorted(templates.values(), key=lambda g: (-len(g), sum(blen(reword(x[4])) for x in g)))
        selected, cur, tpl_ok = [], frontier, 0
        for r in surface:
            cur = align4(cur + blen(reword(r[4])) + 1)
        for g in order:
            c = cur
            for r in g:
                c = align4(c + blen(reword(r[4])) + 1)
            if c <= ROM_END:
                tpl_ok += 1
                for r in g:
                    selected.append(r)
                    cur = align4(cur + blen(reword(r[4])) + 1)
        queued = len(pool) - len(selected)

    cur = frontier
    newoff = {}
    for r in selected:
        new = reword(r[4])
        newoff[r[0]] = (r[1], cur)
        if a.pool:
            r[4] = new
            continue
        r[1] = cur
        r[2] = blen(new) + 1
        r[4] = new
        cur = align4(cur + blen(new) + 1)
    assert cur <= ROM_END, "free zone overflowed"

    print("frontier %#x  budget %dB  used %dB" % (frontier, ROM_END - frontier, cur - frontier))
    nsurf = 0 if a.pool else len(surface)
    print("reworded %d rows: %d surface + %d in %d/%d templates; queued %d; skipped %d%s"
          % (len(selected), nsurf, len(selected) - nsurf, tpl_ok, len(templates),
             queued, len(skipped), "  [pool mode: insert repoints]" if a.pool else ""))
    for i, why in skipped:
        print("  skip line %d: %s" % (i + 1, why))
    if not a.apply:
        shown = 0
        for i, (old, new) in newoff.items():
            if shown < 12:
                print("  line %d  %#x -> %#x  %r" % (i + 1, old, new, rows[i][4][:44]))
                shown += 1
        print("(dry run; --apply to rewrite %s)" % TSV)
        return 0

    out = []
    for i, line in enumerate(open(TSV, encoding="utf-8")):
        if i in newoff:
            r = rows[i]
            out.append("%s\t%d\t%s\t%s\t%s\n" % (hex(r[1]), r[2], r[3], r[4], r[5]))
        else:
            out.append(line)
    with open(TSV, "w", encoding="utf-8", newline="") as f:
        f.write("".join(out))
    print("applied: %d rows rekeyed + reworded" % len(selected))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())