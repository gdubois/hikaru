"""The twelve name-entry marquee chunk rows must stay in step with the painter."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
from gfx_marquee import CHUNK, PAY, chunks  # noqa: E402

TSV = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "patches", "gfx_marquee.tsv")


def test_marquee_rows_match_the_painter():
    rows = [r.rstrip("\n").split("\t") for r in open(TSV, encoding="utf-8")
            if r.strip() and not r.startswith("#")]
    blocks = chunks()
    assert len(blocks) == 14
    # chunks 7-8 are blank canvas in Japanese and in English, so they ship no row
    assert len(rows) == 12, "one row per chunk that carries ink"
    for off, old, new in rows:
        k, rem = divmod(int(off) - PAY, CHUNK)
        assert rem == 0, "row offset %s is off the chunk grid" % off
        assert len(old) == len(new) == CHUNK * 2, "chunk %d not an in-place swap" % k
        assert bytes.fromhex(new) == blocks[k], "chunk %d is not the painter's block" % k
        assert old != new, "chunk %d paints nothing (JP base lost?)" % k
