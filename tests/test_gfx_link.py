"""The shipped link-dialog stage must be exactly what tools/gfx_link.py paints from the
committed map, lines and reference shot - a stale map, a copy edit or a repaint against
drifted bytes all fail here (the pattern of tests/test_gfx_bubbles.py)."""
import os
import sys

import numpy as np
import pytest
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools", "shared", "tools"))
from atlas_codec import TILE  # noqa: E402
from gfx_link import LINES, ROM_RUN, paint  # noqa: E402

ROM = "build/Hikaru no Go (English).gba"
TSV = "patches/gfx_link_dialog.tsv"
SHOT = "docs/re/graphics/link_box_shipped.png"

for need in (ROM, SHOT):
    if not os.path.exists(need):
        pytest.skip("%s not present (built image; reference shots are untracked inputs, "
                    "see docs/re/upstream.md)" % need, allow_module_level=True)


def _rows():
    rows = []
    for ln in open(TSV, encoding="utf-8"):
        if not ln.strip() or ln.startswith("#"):
            continue
        off, old, new = ln.rstrip("\n").split("\t")
        rows.append((int(off), bytes.fromhex(old), bytes.fromhex(new)))
    return rows


def test_stage_rows_are_tile_aligned_replacements():
    rows = _rows()
    assert len(rows) > 100, "%d rows is too few to cover a dialog" % len(rows)
    end = ROM_RUN + 154 * TILE
    for off, old, new in rows:
        assert ROM_RUN <= off and off + len(old) <= end, "row at %d outside the atlas" % off
        assert len(old) == len(new), "row at %d changes ROM size" % off
        assert old != new, "row at %d paints nothing" % off


def test_stage_is_the_painters_output():
    """Undo the stage, re-paint the box, and require the shipped build back."""
    rom = bytearray(open(ROM, "rb").read())
    rows = _rows()
    pre = bytearray(rom)
    for off, old, _ in rows:
        pre[off:off + len(old)] = old
    base = np.asarray(Image.open(SHOT).convert("RGB")).astype(int)
    painted = paint(pre, base, ROM_RUN)
    for off, tile in painted.items():
        assert rom[off:off + TILE] == tile, "stage drift at 0x%06X" % off
    changed = [off for off, tile in painted.items() if pre[off:off + TILE] != tile]
    assert len(changed) > 100, "the painter barely touched the box"


def test_the_copy_is_what_the_dialog_needs():
    """Three lines, upper case, all fitting the 176 px box; the stage covers all three."""
    assert len(LINES) == 3
    for top, x, text in LINES:
        assert text == text.upper() and len(text) * 6 <= 176
        assert 32 <= x and x + len(text) * 6 <= 208, "line %r leaves the box" % text
        assert 40 <= top and top + 7 <= 104, "line %r leaves the box band" % text
