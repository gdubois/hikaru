"""The free-play side-panel rows must stay in step with the painter.

The surface is an 8bpp canvas pool (one byte per screen pixel), not tiles, so the stage's
real risks are addressing ones: writing the same pixel twice, drifting out of the pool, or
painting over the avatar art instead of only the two label rows."""
import os
import sys
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools", "shared", "tools"))
from gfx_font import FONT4, GLYPHS                                                       # noqa: E402
from gfx_panel import (INK, LABELS, POOL, W, X0, Y0, canvas, cell, newbytes,             # noqa: E402
                       paint, rcell, runs)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TSV = os.path.join(ROOT, "patches", "gfx_panel.tsv")
JP = os.path.join(ROOT, "rom", "Hikaru no Go (Japan).gba")


def tsv_rows():
    return [(int(o), bytes.fromhex(old), bytes.fromhex(new))
            for o, old, new in (r.rstrip("\n").split("\t") for r in open(TSV, encoding="utf-8")
                                if r.strip() and not r.startswith("#"))]


def jp():
    """The pool is out of reach of the text stages (proven below), so the base ROM is the
    same pre-gfx canvas build.py applies the stage to."""
    if not os.path.exists(JP):
        pytest.skip("base JP ROM missing")
    return bytearray(open(JP, "rb").read())


def test_rows_are_in_place_inside_the_pool_and_disjoint():
    rs = tsv_rows()
    assert len(rs) > 100, "the panel stage is mostly the two kana rows of both boxes"
    prev_end = 0
    for off, old, new in rs:
        assert len(old) == len(new), "row %X changes the ROM size" % off
        assert old != new, "row %X paints nothing" % off
        assert POOL[0] <= off and off + len(old) <= POOL[1], "row %X leaves the pool" % off
        assert off >= prev_end, "rows %06X and %06X overlap" % (prev_end, off)
        prev_end = off + len(old)


def test_old_bytes_are_the_untouched_jp_canvas():
    """No text stage may reach the panel pool, so `old` must still be the JP canvas."""
    if not os.path.exists(JP):
        pytest.skip("base JP ROM missing")
    base = open(JP, "rb").read()
    for off, old, _new in tsv_rows():
        assert base[off:off + len(old)] == old, "row %X old bytes are not the JP canvas" % off


def test_packing_is_a_bijection():
    """Every pool byte feeds exactly one pixel of the panel column, and `rcell` inverts it."""
    px = [cell(off) for off in range(POOL[0], POOL[1])]
    assert len(set(px)) == POOL[1] - POOL[0], "two pool bytes share one pixel"
    assert all(x - X0 < W for x, _ in px), "the map spills out of the panel column"
    for off in range(POOL[0], POOL[1], 0x37):
        assert rcell(*cell(off)) == off, "rcell does not invert cell at %X" % off


def test_painter_reproduces_the_shipped_new_bytes():
    rom = jp()
    img = canvas(rom)
    shipped = {off: new for off, _old, new in tsv_rows()}
    made = {off: newbytes(img, off, n) for off, n in runs(img, rom, paint(img))}
    assert made == shipped, "the painter no longer writes the shipped stage"


def test_only_the_label_rows_change():
    """Every changed pixel sits in a label row, and is either the capitals' ink or the
    plate's own ramp - never the avatar/edge colour range (0x38-0x3b)."""
    rom = jp()
    img = canvas(rom)
    touched = set(paint(img))
    changed = {}
    for off in range(POOL[0], POOL[1]):           # the pool covers 64x88 px, y72-159
        x, y = cell(off)
        v = img[(y - Y0) * W + (x - X0)]
        if rom[off] != v:
            changed[(x, y)] = v
    assert changed and set(changed) <= touched, "pixels outside the label rows changed"
    for (x, y), v in changed.items():
        assert v == INK or 0x40 <= v <= 0x5F, "pixel (%d,%d) repainted into the avatar art" % (x, y)


def test_labels_keep_the_ruled_words_fonts_and_plate():
    """Ruling 28: the full word wins, the font shrinks; nothing may cross the plate edge x234."""
    want = [("PRISONERS", FONT4, 5), ("MOVES", GLYPHS, 6)] * 2   # both boxes, both labels
    assert [(w, f, p) for w, f, p, _box in LABELS] == want, "labels changed"
    for word, font, pitch, (bx0, by0, _bx1, _by1) in LABELS:
        x0 = bx0 + 3                                   # the kana ink starts 3 px into the box
        width = (len(word) - 1) * pitch + len(font[word[0]][0])
        assert x0 + width - 1 <= 234, "%r at pitch %d crosses the plate" % (word, pitch)
    assert len(LABELS) == 4, "both boxes carry both labels"


def test_english_ink_is_the_kana_colour():
    """The redrawn capitals use the kana's own index, so the plate ramp stays untouched."""
    new = b"".join(n for _o, _old, n in tsv_rows())
    assert new.count(INK) > 100, "the labels are not drawn in the kana's index"
