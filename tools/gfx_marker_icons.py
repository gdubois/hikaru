#!/usr/bin/env python3
"""gfx_marker_icons.py - repaint the kifu-card 黒/白 markers as go-stone icons.

The kifu list / saved-record preview rows carry 16x16 4bpp OBJ markers:
obj#34 box(30,3) (黒) and obj#35 box(30,20) (白) on the f35400 kifu preview
(pass-211 objmap on the EN build). Their glyph art is re-uploaded verbatim
from ROM 0x0BEE84 (黒) and 0x0E7F04 (白) by the per-frame rebuild, and the
黒/白 words cannot fit the 16 px cell (pass-167: narrowest 20 px; widening
into the dense atlas garbles - pass-167b). Decision 42 option (b): repaint
both runs as language-free go-stone icons, a 14 px disc that fits the cell
with a 1 px margin. Measured sharing surface: on the kifu screen the two
runs feed ONLY obj#34/35 (f35400 objmap); the in-match panel's player icons
(f14000 objmap) and the result card (f32000 objmap) consume neither run, so
the repaint changes the kifu preview/summary band and nothing else.

Tile layout (objmap-verified by rendering the old art upright): 2x2 row-major
TL,TR,BL,BR, each 8x8 4bpp, left pixel of a pair = low nibble
(tools/objmap.py nibble decode). The marker OBJs paint from OBJ palette group
0 (probe ROM f35400: solid-index quadrants read 1=188, 2=220, 3=252,
14=100, 15=204 grey; objmap's "pal3" field is NOT the group - measured).
Black stone = 14 body + 2 rim + 3 hilite; white stone = 1 body + 2 rim +
3 hilite; 0 transparent.

    python3 tools/gfx_marker_icons.py ROM --tsv patches/gfx_marker_icons.tsv
    python3 tools/gfx_marker_icons.py ROM --scratch work/gfx/scratch_icons.gba
"""
import argparse

BLACK_OFF = 0x0BEE84          # 黒 glyph run (4 8x8 tiles, 2x2 row-major)
WHITE_OFF = 0x0E7F04          # 白 glyph run
RUN = 128                     # bytes per run

PAL = [0x0, 0x5ef7, 0x6f7b, 0x7fff, 0x1cb1, 0x20b8, 0x20df, 0x4626,
       0x6308, 0x7fec, 0x1cb1, 0x20df, 0x51a8, 0x76c0, 0x318c, 0x6739]

RIM, BODY_B, HIL_B = 2, 14, 3          # black stone: light rim, dark-grey body, white hilite
RIM2, BODY_W, HIL_W = 2, 1, 3          # white stone: light rim, grey body, white hilite
DISC2, RIM2_ = 49, 36                  # r^2 bounds: disc radius 7, rim band 6..7


def icon_pixels(kind):
    """16x16 palette-index grid: 14 px disc centred, 1 px margin, rim band."""
    body, rim, hil = (BODY_B, RIM, HIL_B) if kind == "black" else (BODY_W, RIM2, HIL_W)
    grid = []
    for y in range(16):
        row = []
        for x in range(16):
            r2 = (x + 0.5 - 8) ** 2 + (y + 0.5 - 8) ** 2
            if r2 > DISC2:
                row.append(0)
            elif r2 >= RIM2_:
                row.append(rim)
            elif (x - 5.5) ** 2 + (y - 5.0) ** 2 <= 4:
                row.append(hil)
            else:
                row.append(body)
        grid.append(row)
    return grid


def encode(kind):
    """The 128-byte run: 2x2 row-major tiles, left pixel = low nibble."""
    grid = icon_pixels(kind)
    out = bytearray(RUN)
    for t, (ty, tx) in enumerate(((0, 0), (0, 8), (8, 0), (8, 8))):
        for r in range(8):
            for c in range(8):
                v = grid[ty + r][tx + c]
                j = t * 32 + r * 4 + (c >> 1)
                out[j] = (out[j] & (0x0F if c & 1 else 0xF0)) | (v << ((c & 1) * 4))
    return bytes(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("--tsv", help="write gfx_labels-style rows for both runs")
    ap.add_argument("--scratch", help="write ROM with both runs painted")
    a = ap.parse_args()

    rom = bytearray(open(a.rom, "rb").read())
    rows = []
    for off, kind in ((BLACK_OFF, "black"), (WHITE_OFF, "white")):
        old = bytes(rom[off:off + RUN])
        new = encode(kind)
        rows.append("%d\t%s\t%s" % (off, old.hex(), new.hex()))
        rom[off:off + RUN] = new
    if a.tsv:
        with open(a.tsv, "w", encoding="utf-8", newline="\n") as f:
            f.write("# rom_offset\told_hex\tnew_hex - kifu 黒/白 markers as go-stone "
                    "icons (tools/gfx_marker_icons.py)\n")
            f.write("\n".join(rows) + "\n")
        print("wrote %s (%d rows)" % (a.tsv, len(rows)))
    if a.scratch:
        open(a.scratch, "wb").write(rom)
        print("wrote %s (black stone + white stone)" % a.scratch)


if __name__ == "__main__":
    main()