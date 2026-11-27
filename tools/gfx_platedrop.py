#!/usr/bin/env python3
"""Ruling 36 follow-up: drop the dead mode-button plates on the LIVE name-entry
keypad art (pass 71).

pass 70 painted the kana-mode art blob, but the engine's art operands (repointed in
pass 70 to 0x083E9044) feed the A-Z-mode button row from raw tiles at
0x3E9040-0x3E9500 - mapped by a tile-aligned zeroing sweep at f4600 (boot mode, the
only mode the patched engine reaches). The three dead-cell label/plate tiles and
the plate chrome tile groups are blanked to their face index. The confirm cell's
JP 決定 glyph is kept: it sits on tiles shared across both draw positions
(double-drawn art), so any lettering over it ghosts (p71 cand5); an English label
for it is an engine-side art-swap slice, not a tile edit.

    python3 tools/gfx_platedrop.py <post-text rom> out.tsv

CHROME: raw 4bpp tiles whose blanking removes the plate dividers and the x112 edge
column - offsets from the same sweep. The panel outlines themselves survive: they
are generic panel chrome no zeroing sweep in 0x2CE900-0x2D1000, 0x3E0000-0x3EA000,
0x354000-0x354600 or 0x68000-0x69400 reaches (engine-drawn furniture).
"""
from collections import Counter
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
sys.path.insert(0, __file__.rsplit("/", 1)[0] + "/shared/tools")


# dead-cell label/plate tiles (f4600 azart sweep); tiles whose bbox reaches
# x212+ are the 決定 glyph - kept intact
LABELS = [0x3E90E0, 0x3E9100, 0x3E9120, 0x3E9140, 0x3E9160, 0x3E9180, 0x3E91A0,
          0x3E91C0, 0x3E91E0, 0x3E9200, 0x3E93A0, 0x3E93C0, 0x3E93E0,
          0x3E9400, 0x3E9420, 0x3E9440, 0x3E9460, 0x3E9480, 0x3E94A0, 0x3E94C0]
# plate chrome: divider pair rows (x112-207) + the x112 edge column
CHROME = list(range(0x3E2BF4, 0x3E2E54, 0x20)) + [0x3E2814, 0x3E2834]


def nibbles(rom, o):
    return [(rom[o + p // 2] >> (4 * (p & 1))) & 0xF for p in range(64)]


def main():
    rom = bytearray(open(sys.argv[1], "rb").read())
    for o in LABELS + CHROME:
        m = Counter(nibbles(rom, o)).most_common(1)[0][0]
        rom[o:o + 32] = bytes([m | m << 4] * 32)


    orig = bytes(open(sys.argv[1], "rb").read())
    rows = []
    for o in sorted(set(LABELS + CHROME)):
        for k in range(32):
            if orig[o + k] != rom[o + k]:
                rows.append((o + k, "%02X" % orig[o + k], "%02X" % rom[o + k]))
    runs = []
    for o, a, b in rows:
        if runs and runs[-1][0] + len(runs[-1][1]) // 2 == o:
            runs[-1][1] += b
            runs[-1][2] += a
        else:
            runs.append([o, b, a])
    with open(sys.argv[2], "w", encoding="ascii") as f:
        f.write("# rom_offset\told_hex\tnew_hex\n")
        for o, b, a in runs:
            f.write("%d\t%s\t%s\n" % (o, a, b))
    print("%d bytes in %d runs -> %s" % (sum(len(b) // 2 for _, b, _ in runs), len(runs), sys.argv[2]))


if __name__ == "__main__":
    main()
