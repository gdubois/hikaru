"""Free-region survey logic in tools/gfx_freereg.py: run detection, TSV spans,
the pointer superset scan, and the survey rejections. Synthetic bytes only - no ROM."""
import _boot # noqa: F401
import gfx_freereg


def test_selfcheck():
    gfx_freereg.selfcheck()