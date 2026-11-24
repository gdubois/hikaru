"""The match-setup / link-menu label rows must stay in step with the painter."""
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
from gfx_matchlabels import (FILL, OUTLINE, POSITIONS, RECORDS, TILE, WHITE,  # noqa: E402
                             block, tile_xy)

TSV = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "patches", "gfx_matchlabels.tsv")


def cells(rec):
    """tile index -> canvas (x, y), with the canvas origin of the record's blocks."""
    xy = tile_xy(rec[3])
    ox = min(x for x, _ in xy.values())
    oy = min(y for _, y in xy.values())
    return {t: (x - ox, y - oy) for t, (x, y) in xy.items()}, ox, oy


def nibbles(span_bytes, rec):
    """canvas pixel values of one span: {canvas (x, y): index}."""
    xy, _, _ = cells(rec)
    out = {}
    for t, (x, y) in xy.items():
        for r in range(8):
            for c in range(8):
                b = span_bytes[t * TILE + r * 4 + (c >> 1)]
                out[(x + c, y + r)] = (b >> ((c & 1) * 4)) & 15
    return out


def test_matchlabel_rows_match_the_painter():
    rows = [r.rstrip("\n").split("\t") for r in open(TSV, encoding="utf-8")
            if r.strip() and not r.startswith("#")]
    assert len(rows) == len(RECORDS) + len(POSITIONS) == 22
    spans = []
    for k, (off, old, new) in enumerate(rows[:len(RECORDS)]):
        rec = RECORDS[k]
        pay, span, (x0, y0, x1, y1) = rec[1], rec[2], rec[4]
        assert int(off) == pay, "row %d offset drift" % k
        assert len(old) == len(new) == span * 2, "row %d not an in-place swap" % k
        spans.append((pay, pay + span))
        old_b, new_b = bytes.fromhex(old), bytes.fromhex(new)
        rom = bytearray(pay + span)
        rom[pay:pay + span] = old_b
        assert new_b == block(rom, rec), "row %d is not %r" % (k, rec[6])
        assert old != new, "row %d paints nothing" % k

        jp, en = nibbles(old_b, rec), nibbles(new_b, rec)
        box = {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
        cxy, _, _ = cells(rec)
        cw = max(x for x, _ in cxy.values()) + 8
        ch = max(y for _, y in cxy.values()) + 8
        ex0, ey0, ex1, ey1 = rec[8] if len(rec) > 8 else (0, 0, cw - 1, ch - 1)
        ebox = {(x, y) for x in range(ex0, ex1 + 1) for y in range(ey0, ey1 + 1)}
        assert ebox <= {(x, y) for x in range(cw) for y in range(ch)}, \
            "row %r writes English off its canvas" % rec[0]
        assert "-" not in "".join(rec[6]), "row %r hyphen-splits a word" % rec[0]
        assert sum(1 for v in jp.values() if v), "row %d has no Japanese to erase" % k
        assert sum(1 for (x, y), v in jp.items() if v and (x, y) in box) > 40, \
            "row %r: the ink box misses the Japanese" % rec[0]
        assert not any(v and (x, y) not in ebox for (x, y), v in en.items()), \
            "row %r paints outside its English box" % rec[0]
        assert any(v == WHITE for v in en.values()), "row %r paints no kanji-white body" % k
        assert not set(en.values()) - {FILL, WHITE, OUTLINE}, \
            "row %r paints an index outside the body/edge pair" % k
        assert jp.keys() == en.keys() and all(
            p in box or jp[p] == en[p] or jp[p] == FILL for p in jp), \
            "row %r moved Japanese ink outside its ink box" % rec[0]
    spans.sort()
    for (a0, a1), (b0, b1) in zip(spans, spans[1:]):
        assert a1 <= b0, "rows %06X and %06X overlap" % (a0, b0)


def test_label_moves_land_on_a_real_cell_and_stay_on_screen():
    """position rows patch the (x, y) of a record this table knows, on-screen."""
    rows = [r.rstrip("\n").split("\t") for r in open(TSV, encoding="utf-8")
            if r.strip() and not r.startswith("#")]
    origins = {(x, y): (w, h) for rec in RECORDS for _, x, y, w, h in rec[3]}
    for (label, off, jp, en), (o, old, new) in zip(POSITIONS, rows[len(RECORDS):]):
        assert int(o) == off, "%s: row offset drift" % label
        assert old == struct.pack("<HH", *jp).hex(), "%s: JP xy drift" % label
        assert new == struct.pack("<HH", *en).hex(), "%s: not the patched xy" % label
        w, h = origins[jp]
        assert en[0] + 8 * w <= 240 and en[1] + 8 * h <= 160, "%s: moved off-screen" % label


def test_colour_plate_paints_both_siblings():
    """the 手番 plate cell (192,62) DMAs one of two sibling canvases; both must paint."""
    colour = [r for r in RECORDS if r[6] in (("BLACK",), ("WHITE",))]
    assert [(r[0], r[1], r[4]) for r in colour] == [
        ("黒番", 0x4E729C, (2, 2, 30, 62)), ("白番", 0x4E769C, (2, 2, 30, 62))]
    assert all(r[3] == [(0, 192, 62, 4, 8)] for r in colour), "colour cell moved"


def test_short_words_are_blown_up():
    """the size digit in a 32x32 cell is drawn bigger than raw 5x7 capitals."""
    rec = next(r for r in RECORDS if r[6] == ("9",))
    pay, span = rec[1], rec[2]
    rom = bytearray(pay + span)
    for j in range(pay, pay + span):  # pretend Japanese ink, so the canvas decodes
        rom[j] = 0x11
    body = sum(1 for v in nibbles(block(rom, rec), rec).values() if v == WHITE)
    assert body > 2 * 5 * 7, "the 9 digit is not scaled up to fill its cell"
