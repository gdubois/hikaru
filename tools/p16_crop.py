#!/usr/bin/env python3
"""Zoom crops of a shot for reading small room art.

    python3 tools/p16_crop.py SHOT.png out_prefix x,y,w,h[:name] [x,y,w,h[:name] ...]
"""
from __future__ import annotations

import sys

from PIL import Image


def main() -> int:
    src, out = sys.argv[1], sys.argv[2]
    im = Image.open(src).convert("RGB")
    made = []
    for spec in sys.argv[3:]:
        box, _, name = spec.partition(":")
        x, y, w, h = (int(v) for v in box.split(","))
        z = 8 if w <= 40 else 4
        path = f"{out}_{name or box}.png"
        im.crop((x, y, x + w, y + h)).resize((w * z, h * z), Image.NEAREST).save(path)
        made.append(path)
    print("\n".join(made))
    return 0


if __name__ == "__main__":
    sys.exit(main())
