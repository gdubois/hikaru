#!/usr/bin/env python3
"""gfx_bar.py - straighten the options screen's jagged JP underline bars.

The three underlines under RENAME / ERASE DATA / END are JP brushstrokes (palette
8/9/10) kept byte-identical by pass 72 (docs/re/graphics.md "Options labels"); on
screen they read as ragged streaks with stray pixels. This tool rectangularises
each contiguous run of ink-carrying tiles in the label record into a clean
straight bar: the bar rows (rows where at least half the run's tiles carry ink)
get a full 8px run of that row's modal ink colour, and stray 8/9/10 pixels in
those tiles' other rows are cleared. Emits stage rows (rom_offset TAB old TAB
new) for patches/gfx_labels.tsv; build.py applies them.

    python3 tools/gfx_bar.py ROM [--rec 0x3C2044 0x3C2F84] [--tsv patches/gfx_labels.tsv]
        [--straighten] [--clean]
"""
import argparse
import collections

INK = (8, 9, 10)  # the underline's palette indices; 10 green top, 8 blue mid, 9 dark base


def dec(b):
    """chunky 4bpp 8x8 (the record's fmt) -> 64 indices, row-major."""
    return [v for y in range(8) for byte in b[y * 8:y * 8 + 8]
            for v in (byte & 15, byte >> 4)]


def enc(px):
    return bytes(px[y * 8 + x] | (px[y * 8 + x + 1] << 4)
                 for y in range(8) for x in (0, 2, 4, 6))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("--rec", nargs=2, type=lambda x: int(x, 0), default=[0x3C2044, 0x3C2F84])
    ap.add_argument("--tsv", help="append stage rows to this TSV instead of only reporting")
    ap.add_argument("--straighten", action="store_true",
                    help="clip every bar row of a run to the column span the run's bar rows "
                         "share (the END bar's green rows once stuck out 4px left of blue)")
    ap.add_argument("--clean", action="store_true",
                    help="clear residue indices 11-15 and isolated stray ink dots (the grey "
                         "specks on the plate grid) across the whole record")
    a = ap.parse_args()
    rom = open(a.rom, "rb").read()
    grids = {off: dec(rom[off:off + 32]) for off in range(a.rec[0], a.rec[1], 32)}

    dirty = set()
    if a.clean:
        for off, g in grids.items():
            hit = False
            for y in range(8):
                for x in range(8):
                    i = y * 8 + x
                    if g[i] >= 11:
                        g[i] = 0
                        hit = True
                    elif 0 < g[i] <= 7 and not any(
                            g[ny * 8 + nx]
                            for ny in range(max(0, y - 1), min(7, y + 1) + 1)
                            for nx in range(max(0, x - 1), min(7, x + 1) + 1)
                            if (ny, nx) != (y, x) and g[ny * 8 + nx]):
                        g[i] = 0
                        hit = True
            if hit:
                dirty.add(off)

    tiles = [off for off in sorted(grids) if set(grids[off]) & set(INK)]
    if not tiles and not dirty:
        raise SystemExit("nothing to do in record")
    runs, cur = [], [tiles[0]]
    for off in tiles[1:]:
        if off == cur[-1] + 32:
            cur.append(off)
        else:
            runs.append(cur)
            cur = [off]
    runs.append(cur)

    rows, covered = [], set()
    for run in runs:
        # bar rows: rows where at least half the run's tiles carry ink
        bar = [y for y in range(8)
               if sum(1 for off in run if set(grids[off][y * 8:y * 8 + 8]) & set(INK))
               * 2 >= len(run)]
        colors = {}
        for y in bar:
            cnt = collections.Counter(v for off in run for v in grids[off][y * 8:y * 8 + 8]
                                      if v in INK)
            colors[y] = cnt.most_common(1)[0][0]
        lo, hi = 0, len(run) * 8 - 1
        if a.straighten and bar:
            spans = []
            for y in bar:
                cols = [run.index(off) * 8 + x for off in run for x in range(8)
                        if grids[off][y * 8 + x] in INK]
                if cols:
                    spans.append((min(cols), max(cols)))
            if spans:
                lo = max(s[0] for s in spans)
                hi = min(s[1] for s in spans)
        for off in run:
            covered.add(off)
            old = rom[off:off + 32]
            g = grids[off]
            base = run.index(off) * 8
            for y in bar:
                for x in range(8):
                    g[y * 8 + x] = colors[y] if lo <= base + x <= hi else 0
            for y2 in range(8):
                if y2 not in bar:
                    for x in range(8):
                        if g[y2 * 8 + x] in INK:
                            g[y2 * 8 + x] = 0
            new = enc(g)
            if new != old:
                rows.append((off, old.hex(), new.hex()))
                print("0x%X bar rows %s colors %s span %d-%d" % (off, bar, colors, lo, hi))
    if a.clean:
        for off in sorted(dirty - covered):
            old = rom[off:off + 32]
            new = enc(grids[off])
            if new != old:
                rows.append((off, old.hex(), new.hex()))
                print("0x%X cleaned strays" % off)
    if a.tsv:
        with open(a.tsv, "a") as f:
            for off, old, new in rows:
                f.write("%d\t%s\t%s\n" % (off, old, new))
        print("appended %d rows to %s" % (len(rows), a.tsv))
    else:
        print("%d rows would change" % len(rows))


if __name__ == "__main__":
    main()