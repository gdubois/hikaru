# bandscan.py - scan shots for the lesson-panel rules band signature.
# Band box (from build/remaining_jap_2.ss0, rb notes): glyph face x189-227 y2-12,
# plate mottle top colors (222,222,222)/(231,222,231), ink (57,57,74) bluish dark.
# Signature: >=6 ink-ish px (r<120,g<120, b in 40..130, b>=g) in box x183..236,y0..16,
# plus >=4 bright plate px (min channel >170) in the same box. Prints frame:count pairs.
import sys, glob
import numpy as np
from PIL import Image

def scan(path):
    a = np.asarray(Image.open(path).convert("RGB")).astype(int)
    box = a[0:17, 183:237]
    r, g, b = box[..., 0], box[..., 1], box[..., 2]
    ink = (r < 120) & (g < 120) & (b >= 40) & (b <= 130) & (b >= g)
    bright = (box.min(axis=2) > 170)
    return int(ink.sum()), int(bright.sum())

if __name__ == "__main__":
    for pat in sys.argv[1:]:
        for f in sorted(glob.glob(pat)):
            ink, bright = scan(f)
            if ink >= 6 and bright >= 4:
                print(f"{f} ink={ink} bright={bright}")