"""The seven in-match bubble rows must stay in step with the painter."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
from gfx_bubbles import RECORDS, block  # noqa: E402

TSV = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "patches", "gfx_bubbles.tsv")


def test_bubble_rows_match_the_painter():
    rows = [r.rstrip("\n").split("\t") for r in open(TSV, encoding="utf-8")
            if r.strip() and not r.startswith("#")]
    assert len(rows) == len(RECORDS) == 7
    for k, (off, old, new) in enumerate(rows):
        pay, span = RECORDS[k][1], RECORDS[k][2]
        assert int(off) == pay, "row %d offset drift" % k
        assert len(old) == len(new) == span * 2, "row %d not an in-place swap" % k
        rom = bytearray(pay + span)
        rom[pay:pay + span] = bytes.fromhex(old)
        assert bytes.fromhex(new) == block(rom, RECORDS[k]), "row %d is not %r" % (k, RECORDS[k][7])
        assert old != new, "row %d paints nothing" % k
