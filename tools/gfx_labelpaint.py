#!/usr/bin/env python3
"""Place English lettering at pixel positions on BG-tile label surfaces.

The tile map comes from a tile-aligned zeroing sweep (`tools/mgba_sweep.py --step 0x20`,
windows on the tile grid where `addr % 32 == 0x14`): each window is one 4bpp 8x8 tile and
the sweep prints the box of the pixels it killed, floored to the 8 px grid. That map is
the whole link between the ROM and the screen, so the FACES table below can put any word
at any pixel position the sweep covered - a face rect plus its lines, centred in the rect.

    python3 tools/gfx_labelpaint.py <unstaged rom> tools/labelpaint_tiles.txt out.tsv
"""
from collections import Counter
import re
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
sys.path.insert(0, __file__.rsplit("/", 1)[0] + "/shared/tools")
from gfx_font import FONT6

TILE = re.compile(r"^(0x[0-9A-Fa-f]+) \+0x20\s+\d+ px\s+bbox \((\d+), ?(\d+), ?(\d+), ?(\d+)\)")
BG, INK = 0, 0xE
# Label faces: (x, y, w, h, lines[, ink[, glyph top[, blank]]]). ink is the palette
# index the word is drawn in (default INK); blank overrides the modal plate index
# (ink-heavy tiles have no plate majority to take); glyph top defaults to the rect
# centre. Pass 94 centred the words on the visible faces: SAVE's row 2 is fully
# covered (the widened sweep found tiles at x218/x226), so gtop 115 balances the
# face y99-136; END's row-2 tiles gap at x218-225, so its rect starts at x194 and
# the rect-centred word (x201-217, y145-150) stays inside the covered span.
FACES = [(195, 11, 32, 16, ("GAMES",), 15, None, 0),
         (186, 112, 48, 14, ("SAVE",), 7, 115, None),
         (194, 141, 32, 14, ("END",), 7, None, None)]


def load_tiles(path):
    """ROM tile base -> screen cells, from a tile-aligned fill sweep log.
    A window whose diff spans two cells is one tile the game draws twice (the JP art
    reuses blank tiles), so it is painted at both ends of its bbox. Whole-frame
    windows (code or shared map tiles) are skipped. Bboxes are floored to the 8 px
    tile grid: a partially changed cell reports an origin inside the cell, because
    pixels that already held the fill value show no diff."""
    out = {}
    for line in open(path):
        m = TILE.match(line)
        if not m:
            continue
        x0, y0, x1, y1 = (int(m.group(i)) for i in (2, 3, 4, 5))
        if x1 - x0 > 40 or y1 - y0 > 16:
            continue
        if x1 - x0 == 7 and y1 - y0 == 7:
            # exact 8x8 OBJ region from the marker-poke sweep; origins may be off
            # the 8 px grid, so no flooring here
            cells = [(x0, y0)]
        else:
            x0 &= ~7
            y0 &= ~7
            cells = [(x0, y0)] if x1 - x0 <= 16 else [(x0, y0), ((x1 - 8) & ~7, y0)]
        out[int(m.group(1), 16)] = cells
    return out


def main():
    rom_path, log, out_path = sys.argv[1:4]
    rom = bytearray(open(rom_path, "rb").read())
    tiles = load_tiles(log)
    missing = set()

    def modal(addr):
        """Index the tile is mostly drawn with - its face colour, so blanking a
        pixel keeps the button looking like a button instead of going black."""
        c = Counter()
        for i in range(32):
            b = rom[addr + i]
            c[b & 15] += 1
            c[b >> 4] += 1
        return c.most_common(1)[0][0]

    blank = {addr: modal(addr) for addr in tiles}

    orig, last, missing = {}, {}, set()

    def put(x, y, idx, strict=True):
        found = False
        for addr, cells in tiles.items():
            for cx, cy in cells:
                if cx <= x < cx + 8 and cy <= y < cy + 8:
                    off = addr + (y - cy) * 4 + (x - cx) // 2
                    shift = 4 * ((x - cx) & 1)
                    val = blank[addr] if idx is None else idx
                    orig.setdefault(off, rom[off])
                    rom[off] = rom[off] & ~(0xF << shift) | (val << shift)
                    last[off] = rom[off]
                    found = True
        if strict and not found:
            missing.add((x, y))
    for face in FACES:
        fx, fy, fw, fh, lines = face[:5]
        ink = face[5] if len(face) > 5 else INK
        gtop = face[6] if len(face) > 6 else None
        blank_idx = face[7] if len(face) > 7 else None
        for y in range(fh):
            for x in range(fw):
                # blanking skips pixels no label tile covers (chrome, not ink);
                # only the glyph pass is strict
                put(fx + x, fy + y, blank_idx, strict=False)
        gap = (fh - 6 * len(lines)) // (len(lines) - 1) if len(lines) > 1 else 0
        top = fy + (fh - (6 * len(lines) + gap * (len(lines) - 1))) // 2
        if gtop is not None:
            top = gtop
        for row, word in enumerate(lines):
            x0 = fx + (fw - ((len(word) - 1) * 6 + 5)) // 2
            for i, ch in enumerate(word):
                g = FONT6[ch]
                for gy in range(6):
                    for gx in range(5):
                        if g[gy][gx] == "#":
                            put(x0 + i * 6 + gx, top + row * (6 + gap) + gy, ink)

    print("tiles %d, unmapped pixels %d%s"
          % (len(tiles), len(missing),
             " " + str(sorted(missing)[:8]) if missing else ""))
    if missing:
        return 1
    runs = []
    for off in sorted(orig):
        if orig[off] == last[off]:
            continue
        if runs and off == runs[-1][-1] + 1:
            runs[-1].append(off)
        else:
            runs.append([off])
    if out_path.endswith(".tsv"):
        # byte-run diff in patches/gfx_labels.tsv format, for build.py to apply
        with open(out_path, "w", encoding="ascii") as f:
            f.write("# rom_offset\told_hex\tnew_hex\n")
            for r in runs:
                f.write("%d\t%s\t%s\n" % (
                    r[0],
                    "".join("%02X" % orig[a] for a in r),
                    "".join("%02X" % last[a] for a in r)))
    else:
        open(out_path, "wb").write(rom)
    print("%d bytes in %d runs -> %s" % (sum(map(len, runs)), len(runs), out_path))


if __name__ == "__main__":
    main()
