#!/usr/bin/env python3
"""gfx_rankup.py - redraw the "rank up" banner in English.

Banner art (docs/re/hikago/hikago.xml slots rankup1/rankup2): 0x4FFF04 (64x64,
left part) and 0x4FFB04 (32x64, right cap), stored as **chunky 4bpp 8x8 tiles**
(the game converts them to planar with DMA C2K) - proven by byte-exact tile
search: 69/69 non-blank tiles of the banner match verbatim only under chunky.
In strip order (left block then right cap) it holds one big speech bubble
(rows 0-35, JP "ランクが上がりました" spanning both objects) and three small
bubbles (rows 43-56) whose only ink is a one-glyph pop SFX mark.

Per band the ink inside the bubble is erased (dark pixels reachable from the
band border are outside + bubble outline, so nothing of the outline is touched;
the glyph antialias halo goes with the strokes), then the big bubble gets
`--text` lettered and each small bubble gets a spark - no Japanese is left.

Run against the post-text-patch, pre-gfx ROM so tsv old_hex matches build.py's
drift assert:
    python3 -X utf8 tools/bps.py apply "rom/Hikaru no Go (Japan).gba" \\
        patches/hikago_v0.3_text.bps work/qa/pre_gfx.gba
    python3 -X utf8 tools/gfx_rankup.py --apply
"""
import argparse
from collections import deque

from gfx_labels import block_get, block_put, blit, text_w

W, H = 96, 64
LEFT, RIGHT = 0x4FFF04, 0x4FFB04   # strip = left part then right cap
BUBBLE, INK = 15, 0
BIG = 24                          # band height that gets lettering, not sparks


def get_strip(rom):
    return (block_get(rom, LEFT, 64, 64, "chunky")
            + block_get(rom, RIGHT, 32, 64, "chunky"))


def bands(img):
    """Contiguous row runs that hold art, split on all-transparent rows."""
    out, y = [], 0
    while y < H:
        if any(img[y * W:(y + 1) * W]):
            y0 = y
            while y < H and any(img[y * W:(y + 1) * W]):
                y += 1
            out.append((y0, y))
        else:
            y += 1
    return out


def parts(img, w, h):
    """Interior components of one band: pixel lists inside each bubble."""
    dark = [v <= 4 for v in img]
    outside = bytearray(w * h)
    q = deque(p for p in range(w * h)
              if dark[p] and (p % w in (0, w - 1) or p // w in (0, h - 1)))
    for p in q:
        outside[p] = 1
    while q:
        p = q.popleft()
        x, y = p % w, p // w
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            np = ny * w + nx
            if 0 <= nx < w and 0 <= ny < h and dark[np] and not outside[np]:
                outside[np] = 1
                q.append(np)
    keep = bytearray(w * h)          # bubble outline stays exactly as drawn
    for p in range(w * h):
        if not outside[p]:
            continue
        x, y = p % w, p // w
        for ny in range(max(0, y - 1), min(h, y + 2)):
            for nx in range(max(0, x - 1), min(w, x + 2)):
                keep[ny * w + nx] = 1
    seen = bytearray(w * h)
    out = []
    for p in range(w * h):
        if outside[p] or keep[p] or seen[p]:
            continue
        seen[p] = 1
        q, part = deque([p]), [p]
        while q:
            p = q.popleft()
            x, y = p % w, p // w
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                np = ny * w + nx
                if 0 <= nx < w and 0 <= ny < h and not outside[np] \
                        and not keep[np] and not seen[np]:
                    seen[np] = 1
                    part.append(np)
                    q.append(np)
        out.append((outside, keep, part))
    return out


def erase(img, w, h, outside, keep):
    """Erase glyph ink plus its antialias halo inside the bubbles."""
    ink = [1 if (not outside[p] and not keep[p] and img[p] <= 4) else 0
           for p in range(w * h)]
    for p in range(w * h):
        if img[p] > 11 or outside[p] or keep[p] or ink[p]:
            continue
        x, y = p % w, p // w
        if any(ink[(y + dy) * w + x + dx]
               for dy in (-2, -1, 0, 1, 2) for dx in (-2, -1, 0, 1, 2)
               if 0 <= x + dx < w and 0 <= y + dy < h):
            ink[p] = 1
    for p in range(w * h):
        if ink[p]:
            img[p] = BUBBLE


def letter(img, w, h, part, text, scale):
    rows = {}
    for p in part:
        rows.setdefault(p // w, []).append(p % w)
    wid = {y: max(v) - min(v) + 1 for y, v in rows.items()}
    mw = max(wid.values())
    body = [y for y, wd in wid.items() if wd >= mw * 0.6]   # skip the tail
    y0, y1 = min(body), max(body)
    x0 = min(min(rows[y]) for y in body)
    x1 = max(max(rows[y]) for y in body)
    lines = text.split("|")
    pad = 2
    iw, ih = x1 - x0 + 1 - 2 * pad, y1 - y0 + 1 - 2 * pad
    while scale > 1 and (max(text_w(l, scale) for l in lines) > iw
                         or len(lines) * 7 * scale + (len(lines) - 1) * scale > ih):
        scale -= 1
    gap = max(1, scale)
    y = y0 + pad + (ih - (len(lines) * 7 * scale + (len(lines) - 1) * gap)) // 2
    for line in lines:
        blit(img, w, h, x0 + pad + (iw - text_w(line, scale)) // 2, y, line, scale, INK)
        y += 7 * scale + gap


def spark(img, w, h, part):
    xs = [p % w for p in part]
    ys = [p // w for p in part]
    cx, cy = (min(xs) + max(xs)) // 2, (min(ys) + max(ys)) // 2
    for dx, dy in ((-2, 0), (-1, -1), (-1, 0), (-1, 1), (0, -2), (0, -1), (0, 0),
                   (0, 1), (0, 2), (1, -1), (1, 0), (1, 1), (2, 0)):
        if 0 <= cx + dx < w and 0 <= cy + dy < h:
            img[(cy + dy) * w + cx + dx] = INK


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom", nargs="?", default="work/qa/pre_gfx.gba")
    ap.add_argument("--text", default="RANK|UP!")
    ap.add_argument("--scale", type=int, default=2)
    ap.add_argument("--png")
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()

    rom = open(a.rom, "rb").read()
    img = get_strip(rom)
    for (y0, y1) in bands(img):
        sub = img[y0 * W: y1 * W]
        big = y1 - y0 >= BIG
        comps = [c for c in parts(sub, W, y1 - y0) if len(c[2]) >= 30]
        if comps:
            outside, keep, _ = comps[0]
            erase(sub, W, y1 - y0, outside, keep)
            if big:
                big_part = max(comps, key=lambda c: len(c[2]))[2]
                letter(sub, W, y1 - y0, big_part, a.text, a.scale)
            else:
                for _, _, part in comps:
                    spark(sub, W, y1 - y0, part)
        img[y0 * W: y1 * W] = sub
        print(f"band rows {y0}-{y1}: {'lettered' if big else 'sparked'}")
    rows = []
    for off, w, h, s in ((LEFT, 64, 64, img[:64 * 64]), (RIGHT, 32, 64, img[64 * 64:])):
        new = block_put(s, w, h, "chunky")
        old = rom[off:off + len(new)]
        assert len(new) == len(old) == w * h // 2
        rows.append((off, old.hex(), new.hex()))
        print(f"0x{off:06X}  {len(new)} B  repainted")
    if a.png:
        from PIL import Image
        im = Image.new("L", (W, H))
        im.putdata([v * 17 for v in img])
        im.resize((W * 5, H * 5), Image.NEAREST).save(a.png)
        print("preview ->", a.png)
    if not a.apply:
        return
    tsv = "patches/gfx_labels.tsv"
    try:
        existing = open(tsv, encoding="utf-8").read()
    except FileNotFoundError:
        existing = ""
    if not existing.endswith("\n"):
        existing += "\n"
    existing += "".join("\t".join(map(str, r)) + "\n" for r in rows)
    open(tsv, "w", encoding="utf-8").write(existing)
    print("appended to", tsv)


main()
