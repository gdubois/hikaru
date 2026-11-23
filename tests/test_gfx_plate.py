"""In-match plate label (patches/gfx_plate.tsv): table shape, and every byte it touches
must belong to a plate cell mapped by the committed sweep map tools/plate_map.tsv
(see tools/gfx_plate.py / tools/gfx_platemap.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from gfx_plate import word_mask  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = os.path.join(HERE, "..", "patches", "gfx_plate.tsv")
MAP = os.path.join(HERE, "..", "tools", "plate_map.tsv")


def plate_bytes():
    """ROM bytes the measured map says drive plate pixels."""
    cov = set()
    for line in open(MAP, encoding="utf-8"):
        if line.strip() and not line.startswith("#"):
            b, i, _, _ = line.split("\t")
            cov.add(int(b, 16) + int(i))
    return cov


def mapped_pixels():
    """Screen pixels the measured map assigns to a plate byte."""
    pts = set()
    for line in open(MAP, encoding="utf-8"):
        if line.strip() and not line.startswith("#"):
            _, _, x, y = line.split("\t")
            pts.add((int(x), int(y)))
    return pts


def rows():
    out = []
    for line in open(TABLE, encoding="utf-8"):
        if not line.strip() or line.startswith("#"):
            continue
        off, old, new = line.split("\t")
        out.append((int(off), bytes.fromhex(old), bytes.fromhex(new)))
    return out


def test_table_shape():
    rs = rows()
    assert len(rs) >= 1
    end = None
    for off, old, new in rs:
        assert end is None or off >= end, "overlapping/dupe offset"
        end = off + len(old)
        assert len(old) == len(new), "run length changed"
        assert old != new, "row repaints nothing"


def test_runs_stay_in_the_plate_art():
    cov = plate_bytes()
    for off, old, new in rows():
        for k in range(len(old)):
            if old[k] != new[k]:
                assert off + k in cov, "run at %d byte %d leaves the plate art" % (off, k)


def test_map_is_a_pixel_bijection():
    """The swept map must assign each pixel to one byte per band, or a repaint lands twice."""
    px = {}
    for line in open(MAP, encoding="utf-8"):
        if line.strip() and not line.startswith("#"):
            b, i, x, y = line.split("\t")
            k = (int(x), int(y))
            assert k not in px, "pixel %s claimed twice" % (k,)
            px[k] = (int(b, 16), int(i))


# Four of GAME's 72 ink pixels sit on plate bytes the sweep could not separate (their
# rendered colour matched another block's tag), so they stay panel-coloured - notches in
# the middle strokes of M, E and G. Pinned: a finer tag set that fixes it, or a map that
# loses more pixels, fails here instead of shipping quietly.
KNOWN_UNPAINTED = {(211, 4), (212, 4), (212, 7), (217, 3)}
WORD_AT = (196, 3)


def test_the_word_lands_on_mapped_plate_bytes():
    """The shipped word is drawn where the map has a byte for every ink pixel, except the
    pinned holes; the stage's paintable area must not run past the strip."""
    cov = mapped_pixels()
    text, right = word_mask("GAME")
    x0, y0 = WORD_AT
    assert right == 23 and len(text) == 72, (right, len(text))
    unpainted = {(x + x0, y + y0) for x, y in text} - cov
    assert unpainted == KNOWN_UNPAINTED, sorted(unpainted ^ KNOWN_UNPAINTED)
    assert x0 >= 176 and x0 + right <= 239, "the word leaves the plate strip"
