"""Free-region survey logic in tools/gfx_freereg.py: run detection, TSV spans,
the pointer superset scan, and the survey rejections. Synthetic bytes only - no ROM."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import gfx_freereg


def test_selfcheck():
    gfx_freereg.selfcheck()