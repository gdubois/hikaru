"""The sibling link-message records (pass 61: the LINK FAILED dialog and the CONNECTING...
label) must be exactly what tools/gfx_atlas_text.py paints from the committed cell maps, the
line recipes and the committed roles shot - an edited map, a drifted old byte or a re-typed
line all fail here (the pattern of tests/test_gfx_link.py)."""
import os
import sys

import numpy as np
import pytest
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from atlas_codec import TILE, enc  # noqa: E402
from gfx_atlas_text import canvas, load_map, roles, tile_for  # noqa: E402

ROM = "build/Hikaru no Go (English).gba"
TSV = "patches/gfx_linkmsg.tsv"

BASE_FAIL = "docs/re/graphics/link_box_shipped.png"   # roles off the shipped STARTING LINK PLAY dialog
BASE_LABEL = "docs/re/graphics/link_label_forced.png"  # roles off the label record's own frame
# (the label record's cells sit over different plate colours in the two frames, so the ink and
# outline indices resolve differently - the label pass needs its own base shot)

# (run base, committed tilecells map, roles base, [(top, x, text)]) - HG-04 payload tiles only,
# the record headers at 0x3C4724 / 0x3C4254 are never written.
PASSES = (
    (0x3C4734, "patches/gfx_linkfail_cells.txt", BASE_FAIL,
     [(48, 83, "LINK FAILED."),
      (64, 51, "CHECK THAT THE CABLE IS"),
      (80, 61, "CONNECTED CORRECTLY.")]),
    (0x3C4264, "patches/gfx_linkwait_cells.txt", BASE_LABEL,
     [(68, 86, "CONNECTING...")]),
)
PAYLOADS = ((0x3C4734, 0x3C4734 + 0x1300), (0x3C4264, 0x3C4264 + 0x4C0))

if not os.path.exists(ROM):
    pytest.skip("needs the built ROM", allow_module_level=True)


def _rows():
    rows = []
    for ln in open(TSV, encoding="utf-8"):
        if not ln.strip() or ln.startswith("#"):
            continue
        off, old, new = ln.rstrip("\n").split("\t")
        rows.append((int(off), bytes.fromhex(old), bytes.fromhex(new)))
    return rows


def test_rows_are_equal_length_replacements_inside_the_records():
    rows = _rows()
    assert len(rows) > 100, "%d rows is too few to cover two dialogs" % len(rows)
    for off, old, new in rows:
        assert any(lo <= off and off + len(old) <= hi for lo, hi in PAYLOADS), \
            "row at %d is outside both record payloads" % off
        assert len(old) == len(new), "row at %d changes ROM size" % off
        assert old != new, "row at %d paints nothing" % off


def test_stage_is_the_painters_output():
    """Undo the stage, re-paint both records from the committed inputs, demand this build."""
    rom = bytearray(open(ROM, "rb").read())
    cur = pre = bytearray(rom)
    for off, old, _ in _rows():
        pre[off:off + len(old)] = old
    cur = bytearray(pre)
    painted = 0
    for run, mapfile, baseimg, lines in PASSES:
        base = np.asarray(Image.open(baseimg).convert("RGB")).astype(int)
        core, shade = canvas(lines)
        for t, cells in sorted(load_map(mapfile, run)):
            ox, oy = max(cells, key=lambda c: core[c[1]:c[1] + 8, c[0]:c[0] + 8].sum())
            _, ink, outline = roles(cur, run, base, t, ox, oy)
            tile = enc(tile_for(core, shade, ink, outline, ox, oy))
            if cur[run + t * TILE:run + (t + 1) * TILE] != tile:
                painted += 1
            cur[run + t * TILE:run + (t + 1) * TILE] = tile
    assert cur == rom, "stage does not reproduce the shipped bytes"
    assert painted > 100, "the painter barely touched the records"


def test_the_copy_fits_measured_boxes():
    """Every line upper case and inside its measured dialog box."""
    boxes = {"failure": (32, 208, 40, 104), "label": (80, 176, 56, 88)}
    for run, _mapfile, _base, lines in PASSES:
        lo, hi, ylo, yhi = boxes["label" if run == 0x3C4264 else "failure"]
        for top, x, text in lines:
            assert text == text.upper()
            assert lo <= x and x + len(text) * 6 <= hi, "line %r leaves the box" % text
            assert ylo <= top and top + 7 <= yhi, "line %r leaves the box band" % text
    # centring came from the JP ink extents (docs/re/multiplayer.md, pass 61): the three failure
    # lines stay narrower than the kana they replace (72/138/120 vs 119/172/147 px); the label
    # line is 78 px, 11 px wider than its 67 px of kana but inside the label plate box.
    widths = [len(t) * 6 for _, _, _, lines in PASSES for _, _, t in lines]
    assert widths[:3] == [72, 138, 120]
    assert all(e < j for e, j in zip(widths[:3], [119, 172, 147])), widths
