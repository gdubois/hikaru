#!/usr/bin/python3 -X utf8
"""p6_labels.py - redraw tile-drawn GBA menu labels in English (Phase 6).

Menu chrome (archive header/buttons, options items, link menu, match setup) is 4bpp tile
art held raw in the ROM in the GBA planar form the PPU reads (8bpp for the 8bpp objects),
laid out row-major for the object's w x h box. We decode one such block, clear its ink to
transparent, draw English text in a 5x7 font, re-encode and append an equal-length row to
retile.tsv (rom_offset TAB old_hex TAB new_hex).

  p6_labels.py label ROM --off 0x4FF6B4 --w 32 --h 32 --fmt gba --text "PLAYER|DATA" \
                 [--scale 1] [--stripw 64 --xoff 0] [--fg I] [--bg FILL] \
                 --pal PAL.BIN --palidx BANK --tsv TSV --png PNG [--apply]
A label that spans two objects (the 64x32 header) is two calls sharing --stripw/--xoff.
"""
import argparse, collections, sys

sys.path.insert(0, "tools")
from p6_gfx import decode, encode, read_pal

FONT = {
 ' ': '.....|.....|.....|.....|.....|.....|.....',
 'A': '.###.|#...#|#...#|#####|#...#|#...#|#...#',
 'B': '####.|#...#|#...#|####.|#...#|#...#|####.',
 'C': '.###.|#...#|#....|#....|#....|#...#|.###.',
 'D': '####.|#...#|#...#|#...#|#...#|#...#|####.',
 'E': '#####|#....|#....|####.|#....|#....|#####',
 'F': '#####|#....|#....|####.|#....|#....|#....',
 'G': '.###.|#...#|#....|#.###|#...#|#...#|.###.',
 'H': '#...#|#...#|#...#|#####|#...#|#...#|#...#',
 'I': '#####|..#..|..#..|..#..|..#..|..#..|#####',
 'J': '..###|...#.|...#.|...#.|...#.|#..#.|.##..',
 'K': '#...#|#..#.|#.#..|##...|#.#..|#..#.|#...#',
 'L': '#....|#....|#....|#....|#....|#....|#####',
 'M': '#...#|##.##|#.#.#|#.#.#|#...#|#...#|#...#',
 'N': '#...#|##..#|##..#|#.#.#|#..##|#..##|#...#',
 'O': '.###.|#...#|#...#|#...#|#...#|#...#|.###.',
 'P': '####.|#...#|#...#|####.|#....|#....|#....',
 'Q': '.###.|#...#|#...#|#...#|#.#.#|#..##|.####',
 'R': '####.|#...#|#...#|####.|#.#..|#..#.|#...#',
 'S': '.####|#....|#....|.###.|....#|....#|####.',
 'T': '#####|..#..|..#..|..#..|..#..|..#..|..#..',
 'U': '#...#|#...#|#...#|#...#|#...#|#...#|.###.',
 'V': '#...#|#...#|#...#|#...#|#...#|.#.#.|..#..',
 'W': '#...#|#...#|#...#|#.#.#|#.#.#|##.##|#...#',
 'X': '#...#|#...#|.#.#.|..#..|.#.#.|#...#|#...#',
 'Y': '#...#|#...#|.#.#.|..#..|..#..|..#..|..#..',
 'Z': '#####|....#|...#.|..#..|.#...|#....|#####',
 '0': '.###.|#...#|#..##|#.#.#|##..#|#...#|.###.',
 '1': '..#..|.##..|..#..|..#..|..#..|..#..|.###.',
 '2': '.###.|#...#|....#|...#.|..#..|.#...|#####',
 '3': '####.|....#|....#|.###.|....#|....#|####.',
 '4': '...#.|..##.|.#.#.|#..#.|#####|...#.|...#.',
 '5': '#####|#....|####.|....#|....#|#...#|.###.',
 '6': '.###.|#...#|#....|####.|#...#|#...#|.###.',
 '7': '#####|....#|...#.|..#..|..#..|..#..|..#..',
 '8': '.###.|#...#|#...#|.###.|#...#|#...#|.###.',
 '9': '.###.|#...#|#...#|.####|....#|#...#|.###.',
 '.': '.....|.....|.....|.....|.....|.##..|.##..',
 ',': '.....|.....|.....|.....|.....|.##..|..#..',
 '-': '.....|.....|.....|#####|.....|.....|.....',
 ':': '.....|..#..|..#..|.....|..#..|..#..|.....',
 '/': '....#|....#|...#.|..#..|.#...|#....|#....',
 '!': '..#..|..#..|..#..|..#..|..#..|.....|..#..',
 '?': '.###.|#...#|....#|...#.|..#..|.....|..#..',
 '%': '##..#|##.#.|...#.|..#..|.#...|.#.##|#..##',
 "'": '..#..|..#..|.....|.....|.....|.....|.....',
 '(': '...#.|..#..|.#...|.#...|.#...|..#..|...#.',
 ')': '.#...|..#..|...#.|...#.|...#.|..#..|.#...',
 '+': '.....|..#..|..#..|#####|..#..|..#..|.....',
}
# ch -> (7 row bitmasks, bit 4 = left pixel, drawn width)
G = {}
for _ch, _spec in FONT.items():
    _rows = _spec.split("|")
    assert len(_rows) == 7 and all(len(_r) == 5 for _r in _rows), _ch
    _b = [int(_r.replace("#", "1").replace(".", "0"), 2) for _r in _rows]
    _w = 5
    while _w > 1 and all((r >> (5 - _w)) & 1 == 0 for r in _b):
        _w -= 1
    G[_ch] = (_b, _w)


def text_w(s, scale=1):
    return sum(G[c][1] + 1 for c in s) * scale - scale


def blit(img, w, h, x, y, s, scale, fg):
    cx = x
    for c in s:
        b, gw = G[c]
        for gy in range(7):
            for gx in range(gw):
                if not (b[gy] >> (4 - gx)) & 1:
                    continue
                for sy in range(scale):
                    for sx in range(scale):
                        px, py = cx + gx * scale + sx, y + gy * scale + sy
                        if 0 <= px < w and 0 <= py < h:
                            img[py * w + px] = fg
        cx += (gw + 1) * scale
    return cx - x


def block_get(rom, off, w, h, fmt):
    tsz = {"gba": 32, "chunky": 32, "gba8": 64}[fmt]
    b = rom[off:off + (w * h if fmt == "gba8" else w * h // 2)]
    assert len(b) == (w // 8) * (h // 8) * tsz, (len(b), w, h, fmt)
    tiles = []
    for t in range(len(b) // tsz):
        tiles.append(decode(fmt, b[t * tsz:t * tsz + tsz]))
    tw = w // 8
    return [tiles[(y // 8) * tw + x // 8][(y % 8) * 8 + x % 8]
            for y in range(h) for x in range(w)]


def block_put(img, w, h, fmt):
    tw = w // 8
    out = []
    for ty in range(h // 8):
        for tx in range(tw):
            out.append(encode(fmt, [img[(ty * 8 + y) * w + tx * 8 + x]
                                    for y in range(8) for x in range(8)]))
    return b"".join(out)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    lp = sub.add_parser("label")
    lp.add_argument("rom")
    lp.add_argument("--off", type=lambda x: int(x, 0))
    lp.add_argument("--w", type=int)
    lp.add_argument("--h", type=int)
    lp.add_argument("--fmt", choices=["gba", "gba8", "chunky"], default="gba")
    lp.add_argument("--objmap", help="objmap file from p6_gfx objmap")
    lp.add_argument("--obj", type=int, help="object id to take geometry from")
    lp.add_argument("--text", help="lines separated by |; omit to dump the block unchanged")
    lp.add_argument("--scale", type=int, default=1)
    lp.add_argument("--stripw", type=int, help="virtual width when the label spans blocks")
    lp.add_argument("--xoff", type=int, default=0, help="this block's x inside --stripw")
    lp.add_argument("--fg", type=lambda x: int(x, 0), default=None, help="ink index")
    lp.add_argument("--bg", type=lambda x: int(x, 0), default=None, help="fill index (default 0 = transparent)")
    lp.add_argument("--pal", help="pal.bin for the preview")
    lp.add_argument("--palidx", type=int, default=16, help="palette BANK (OBJ bank 0 = 16)")
    lp.add_argument("--tsv")
    lp.add_argument("--png", required=True)
    lp.add_argument("--apply", action="store_true")
    a = ap.parse_args()

    if a.objmap:
        for row in open(a.objmap):
            f = row.strip().split(",")
            if len(f) == 8 and int(f[0]) == a.obj:
                a.off, a.w, a.h = int(f[7]), int(f[3]), int(f[4])
                a.fmt = "gba8" if int(f[5]) else "gba"
                a.palidx = 0 if int(f[5]) else 16 + int(f[6])
                break
        else:
            raise SystemExit("obj %s not in %s" % (a.obj, a.objmap))
    if a.off is None or not a.w or not a.h:
        raise SystemExit("--off/--w/--h or --objmap/--obj required")
    rom = bytearray(open(a.rom, "rb").read())
    old = bytes(rom[a.off:a.off + (a.w * a.h if a.fmt == "gba8" else a.w * a.h // 2)])
    img = block_get(rom, a.off, a.w, a.h, a.fmt)
    cnt = collections.Counter(img)
    ncol = 256 if a.fmt == "gba8" else 16
    pbase = 0 if a.fmt == "gba8" else a.palidx * 16
    pal = read_pal(a.pal)
    col = [pal[pbase + i] if pbase + i < len(pal) else (0, 0, 0) for i in range(ncol)]
    lum = [0.3 * r + 0.6 * g + 0.1 * b for r, g, b in col]
    if a.text:
        if a.bg is not None:
            for i in range(len(img)):
                if img[i]:
                    img[i] = a.bg
            fill = a.bg
        else:
            dark = [i for i in range(1, ncol) if lum[i] < 128 and cnt.get(i, 0)]
            lite = [i for i in range(1, ncol) if lum[i] >= 128 and cnt.get(i, 0)]
            if not dark or not lite:
                raise SystemExit("block uses one brightness class only; pass --bg")
            ink, base = ((dark, lite) if sum(cnt[i] for i in dark) <= sum(cnt[i] for i in lite)
                         else (lite, dark))
            fill = max(base, key=lambda i: cnt[i])
            inkdark = ink is dark
            for i in range(len(img)):
                p = img[i]
                if p and ((lum[p] < 128) == inkdark):
                    img[i] = fill
        fg = a.fg if a.fg is not None else max(range(1, ncol), key=lambda i: abs(lum[i] - lum[fill]))
        lines = a.text.split("|")
        sw = a.stripw or a.w
        lh = 8 * a.scale
        y = (a.h - len(lines) * lh) // 2 + (a.scale - 1)
        for lnn in lines:
            x = (sw - text_w(lnn, a.scale)) // 2 - a.xoff
            blit(img, a.w, a.h, x, y, lnn, a.scale, fg)
            y += lh
        print("label 0x%X %dx%d %s fill=%d fg=%d" % (a.off, a.w, a.h, a.fmt, fill, fg))
    else:
        fg = -1
    new = block_put(img, a.w, a.h, a.fmt)
    assert len(new) == len(old)
    if a.text:
        if not a.tsv:
            raise SystemExit("--tsv required with --text")
        with open(a.tsv, "a") as f:
            f.write("%d\t%s\t%s\n" % (a.off, old.hex(), new.hex()))
    pidx = col + [(0, 0, 0)] * (256 - ncol)
    if a.fmt != "gba8":
        pidx[0] = (255, 0, 255)
    from PIL import Image
    z = 4
    im = Image.new("P", (a.w, a.h))
    im.putpalette([v for c in pidx for v in c][:768])
    im.putdata(img)
    im.resize((a.w * z, a.h * z), Image.NEAREST).save(a.png)
    if a.apply:
        rom[a.off:a.off + len(new)] = new
        open(a.rom, "wb").write(rom)
    print("label 0x%X %dx%d fmt=%s fg=%s -> %s" % (a.off, a.w, a.h, a.fmt,
          a.fg if a.fg is not None else "auto", a.png))


if __name__ == "__main__":
    main()
