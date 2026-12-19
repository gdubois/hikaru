#!/usr/bin/env python3
"""caret_pitch.py - name-band caret pitch gate (open bug U5, pass 206 addendum).

The name-entry caret bracket must advance one 8 px slot per committed character,
the same pitch the narrow-name hook gives the glyphs. The engine's caret writer
kept the JP 16 px slot pitch, so the bracket drifts +8 px per slot past the last
glyph. This tool measures the caret's left edge in full-frame shots and asserts
the per-frame advance with --expect; a non-zero exit is the gate.

Pure pixel logic only (no emulator): shots come from
`python3 -X utf8 tools/mgba_run.py ROM --route tools/routes/name_entry_caret.txt
--shot-out work/qa/caret` (or any mgba_run --shot directory). Frames are ordered
by the fNNNNNN suffix mgba_run writes; frames without a caret are skipped.

    python3 -X utf8 tools/caret_pitch.py --expect 8 work/qa/caret/*.png
"""
import argparse
import re
import sys

from PIL import Image

# The name field lives between the left label and the right-side UI text; the
# band background is the exact lavender (57,16,123) the scene paints.
BAND_BG = (57, 16, 123)
FIELD_X0, FIELD_X1 = 84, 159


def classify(px):
    """'W' glyph-white, 'C' caret-bracket blue, None band/background/other."""
    r, g, b = px
    if b > 140 and b > r + 40 and b > g + 40:
        return "C"
    if min(r, g, b) < 190:
        return None
    return "W"


def band_rows(px, w, h):
    rows = []
    for y in range(h):
        n = sum(1 for x in range(w) if px[x, y] == BAND_BG)
        if n > 40:
            rows.append(y)
    return (min(rows), max(rows)) if rows else None


def runs(xs, min_span=2):
    out = []
    for x in sorted(set(xs)):
        if out and x == out[-1][1] + 1:
            out[-1][1] = x
        else:
            out.append([x, x])
    return [(a, b) for a, b in out if b - a >= min_span]


def measure(path):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    px = im.load()
    band = band_rows(px, w, h)
    if band is None:
        return None
    y0, y1 = band
    cols = {"W": [], "C": []}
    for y in range(y0, y1 + 1):
        for x in range(w):
            c = classify(px[x, y])
            if c:
                cols[c].append(x)
    glyphs = runs([x for x in cols["W"] if FIELD_X0 <= x <= FIELD_X1])
    caret = runs(cols["C"])
    left = caret[0][0] if caret else None
    return {"band": (y0, y1), "glyphs": glyphs, "caret": caret, "caret_left": left}


def frame_no(path):
    m = re.search(r"_f(\d+)\.png$", path.replace("\\", "/"))
    return int(m.group(1)) if m else 0


def caret_pitches(frames):
    """Caret advance per committed slot, in shot order; frames without a caret are
    skipped and consecutive frames between two commits repeat one left edge, so
    repeated values collapse before differencing."""
    seq = [m["caret_left"] for f, m in frames if m and m["caret_left"] is not None]
    distinct = [v for i, v in enumerate(seq) if i == 0 or v != seq[i - 1]]
    return [distinct[i] - distinct[i - 1] for i in range(1, len(distinct))]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("shots", nargs="+")
    ap.add_argument("--expect", type=int, default=None,
                    help="required caret advance per frame; non-zero exit on mismatch")
    a = ap.parse_args(argv)
    frames = [(frame_no(p), measure(p)) for p in sorted(a.shots, key=frame_no)]
    bad = 0
    for f, m in frames:
        if m is None:
            print("f%06d NO BAND" % f)
            continue
        print("f%06d band y%d-%d glyph-W %s caret-C %s left %s"
              % (f, m["band"][0], m["band"][1], m["glyphs"], m["caret"], m["caret_left"]))
    pitches = caret_pitches(frames)
    print("caret pitches:", pitches)
    if a.expect is not None:
        if not pitches:
            print("FAIL: no caret frames measured")
            bad = 1
        elif any(p != a.expect for p in pitches):
            print("FAIL: caret advance %s != %s per slot" % (pitches, a.expect))
            bad = 1
        else:
            print("ok: caret advance %s per slot" % a.expect)
    return bad


if __name__ == "__main__":
    sys.exit(main())
