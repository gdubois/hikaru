"""Column-ink scan of a shot band: group x-columns whose pixels match a rule.

Pass-195 banner probes used it to measure glyph advance and inter-glyph gaps
on the name_warn banner (EN yellow vs JP orange ink). Usage:
    python3 tools/banner_ink_scan.py SHOT.png --y0 24 --y1 44 --rule orange
"""
import argparse

from PIL import Image

RULES = {
    "yellow": lambda p: p[0] > 140 and p[1] > 110 and p[2] < 120,
    "orange": lambda p: p[0] > 140 and p[1] < 110 and p[2] < 110,
}


def ink_runs(path, y0, y1, rule, x0=0, x1=240):
    """Return [(start, end), ...] inclusive x-runs of columns with >=1 hit in band."""
    im = Image.open(path).convert("RGB")
    x1 = min(x1, im.width)
    runs = []
    blank = True
    for x in range(x0, x1):
        hit = any(rule(im.getpixel((x, y))) for y in range(y0, y1))
        if hit and blank:
            runs.append([x, x])
            blank = False
        elif hit:
            runs[-1][1] = x
        else:
            blank = True
    return [(a, b) for a, b in runs]


def gaps(runs):
    return [runs[i + 1][0] - runs[i][1] - 1 for i in range(len(runs) - 1)]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("shot")
    ap.add_argument("--y0", type=int, default=24)
    ap.add_argument("--y1", type=int, default=44)
    ap.add_argument("--rule", choices=sorted(RULES), default="orange")
    a = ap.parse_args(argv)
    runs = ink_runs(a.shot, a.y0, a.y1, RULES[a.rule])
    print("runs:", [(x, y, y - x + 1) for x, y in runs])
    print("gaps:", gaps(runs))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())