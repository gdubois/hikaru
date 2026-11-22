#!/usr/bin/env python3
"""p6_montage.py - tile screenshot shots into one sheet for a single read.

Route probes produce 4-8 shots per run; reading them one by one costs a turn each.
usage: p6_montage.py OUT.png [--cols 3] [--scale 2] PNG [PNG ...]
"""
import argparse

from PIL import Image


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--cols", type=int, default=3)
    ap.add_argument("--scale", type=int, default=2)
    ap.add_argument("pngs", nargs="+")
    a = ap.parse_args()

    ims = [Image.open(p).convert("RGB") for p in a.pngs]
    w, h = ims[0].size
    s, cols = a.scale, min(a.cols, len(ims))
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (w * s + 4), rows * (h * s + 16)), (24, 24, 24))
    for i, im in enumerate(ims):
        x, y = (i % cols) * (w * s + 4), (i // cols) * (h * s + 16)
        sheet.paste(im.resize((w * s, h * s), Image.NEAREST), (x, y + 14))
    sheet.save(a.out)
    print("%d shots -> %s" % (len(ims), a.out))


if __name__ == "__main__":
    main()
