"""The six in-match SELECT-bar word rows must stay in step with the painter."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
from gfx_barwords import WORD0, STRIDE, WORDS, block  # noqa: E402

TSV = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "patches", "gfx_barwords.tsv")


def test_barword_rows_match_the_painter():
    rows = [r.rstrip("\n").split("\t") for r in open(TSV, encoding="utf-8")
            if r.strip() and not r.startswith("#")]
    assert len(rows) == len(WORDS) == 6
    for k, (off, old, new) in enumerate(rows):
        assert int(off) == WORD0 + STRIDE * k, "row %d offset drift" % k
        assert len(old) == len(new) == STRIDE * 2, "row %d not an in-place swap" % k
        assert bytes.fromhex(new) == block(WORDS[k]), "row %d is not %r" % (k, WORDS[k])
        assert old != new, "row %d paints nothing" % k
