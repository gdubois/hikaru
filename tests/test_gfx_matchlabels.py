"""The match-setup / link-menu label rows must stay in step with the painter."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
from gfx_matchlabels import RECORDS, TILE, block, tile_xy  # noqa: E402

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
    assert len(rows) == len(RECORDS) == 18
    spans = []
    for k, (off, old, new) in enumerate(rows):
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
        ex0, ey0, ex1, ey1 = rec[8] if len(rec) > 8 else (x0, y0, x1, y1)
        ebox = {(x, y) for x in range(ex0, ex1 + 1) for y in range(ey0, ey1 + 1)}
        assert ebox <= box, "row %r writes English outside the cleared box" % rec[0]
        assert "-" not in "".join(rec[6]), "row %r hyphen-splits a word" % rec[0]
        assert sum(1 for v in jp.values() if v), "row %d has no Japanese to erase" % k
        assert sum(1 for (x, y), v in jp.items() if v and (x, y) in box) > 40, \
            "row %r: the ink box misses the Japanese" % rec[0]
        assert not any(v and (x, y) not in ebox for (x, y), v in en.items()), \
            "row %r paints outside its English box" % rec[0]
        assert jp.keys() == en.keys() and all(
            jp[p] == en[p] for p in jp if p not in box), \
            "row %r touched pixels outside its ink box" % rec[0]
    spans.sort()
    for (a0, a1), (b0, b1) in zip(spans, spans[1:]):
        assert a1 <= b0, "rows %06X and %06X overlap" % (a0, b0)
