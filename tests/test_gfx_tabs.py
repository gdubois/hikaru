"""In-match tab labels (patches/gfx_tabs.tsv): table shape and the 3 px cap font."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools", "shared", "tools"))
from gfx_font import FONT3
from gfx_tabs import LABELS, PITCH, GW

TABLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "patches", "gfx_tabs.tsv")


def test_table_shape():
    rows = [l.split("\t") for l in open(TABLE, encoding="utf-8").read().splitlines()
            if l.strip() and not l.startswith("#")]
    assert len(rows) >= 6
    blocks = {base for base, _, _ in LABELS}
    seen = set()
    for off, old, new in rows:
        off = int(off)
        assert off not in seen, "overlapping/dupe offset"
        seen.add(off)
        o, n = bytes.fromhex(old), bytes.fromhex(new)
        assert len(o) == len(n), "run length changed"
        # blocks reach the screen skewed by -4 (see tools/gfx_tabs.py)
        assert any(base - 4 <= off and off + len(n) <= base + 0x7C
                   for base, _, _ in LABELS), "run %d leaves a label block" % off


def test_caps_fit_one_line_of_four():
    # 16 px cells: a 4-letter line must fit, and every used letter must be 6x3 ink.
    assert 4 * PITCH - (PITCH - GW) <= 16
    letters = {c for _, top, bot in LABELS for w in (top, bot) if w for c in w}
    for c in sorted(letters):
        g = FONT3[c]
        assert any("#" in r for r in g), "%s is blank" % c
