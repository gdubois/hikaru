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
    a = ap.parse_args()
    rom = open(a.rom, "rb").read()
    tiles = [off for off in range(a.rec[0], a.rec[1], 32)
             if set(dec(rom[off:off + 32])) & set(INK)]
    if not tiles:
        raise SystemExit("no ink tiles in record")
    runs, cur = [], [tiles[0]]
    for off in tiles[1:]:
        if off == cur[-1] + 32:
            cur.append(off)
        else:
            runs.append(cur)
            cur = [off]
    runs.append(cur)

    rows = []
    for run in runs:
        grids = {off: dec(rom[off:off + 32]) for off in run}
        # bar rows: rows where at least half the run's tiles carry ink
        bar = [y for y in range(8)
               if sum(1 for g in grids.values() if set(g[y * 8:y * 8 + 8]) & set(INK))
               * 2 >= len(run)]
        colors = {}
        for y in bar:
            cnt = collections.Counter(v for g in grids.values()
                                      for v in g[y * 8:y * 8 + 8] if v in INK)
            colors[y] = cnt.most_common(1)[0][0]
        for off in run:
            old = rom[off:off + 32]
            g = grids[off]
            for y in bar:
                for x in range(8):
                    g[y * 8 + x] = colors[y]
            for y2 in range(8):
                if y2 not in bar:
                    for x in range(8):
                        if g[y2 * 8 + x] in INK:
                            g[y2 * 8 + x] = 0
            new = enc(g)
            if new != old:
                rows.append((off, old.hex(), new.hex()))
                print("0x%X bar rows %s colors %s" % (off, bar, colors))
    if a.tsv:
        with open(a.tsv, "a") as f:
            for off, old, new in rows:
                f.write("%d\t%s\t%s\n" % (off, old, new))
        print("appended %d rows to %s" % (len(rows), a.tsv))
    else:
        print("%d rows would change" % len(rows))


if __name__ == "__main__":
    main()
