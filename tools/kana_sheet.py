#!/usr/bin/env python3
"""Render a kana_ink template map's shot rows into a montage PNG, in map order, so
a hand-written map can be looked at instead of trusted (8 px cells, 20 per row).

  python3 -X utf8 tools/kana_sheet.py work/gfx/g1hunt/map4.tsv out.png [limit]
"""
import sys

from PIL import Image

MAP, OUT = sys.argv[1], sys.argv[2]
LIMIT = int(sys.argv[3]) if len(sys.argv) > 3 else 200

cells, per = [], 8
for line in open(MAP, encoding="utf-8"):
    code, kind, ref = line.rstrip("\n").split("\t")
    if kind != "shot" or len(cells) >= LIMIT:
        continue
    png, xy = ref.split(":")
    x, y = (int(v) for v in xy.split(","))
    cells.append((code, Image.open(png).convert("RGB").crop((x, y, x + 8, y + 8))))

cols = 20
sheet = Image.new("RGB", (cols * 12, ((len(cells) + cols - 1) // cols) * 12), (40, 40, 40))
for i, (_code, im) in enumerate(cells):
    sheet.paste(im, ((i % cols) * 12 + 2, (i // cols) * 12 + 2))
sheet.save(OUT)
print(f"{OUT}: {len(cells)} of {sum(1 for l in open(MAP, encoding='utf-8') if '\tshot\t' in l)}")
