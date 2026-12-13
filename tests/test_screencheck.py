"""screencheck gates. Synthetic bitmaps prove the fail path of both predicates with
no emulator; the emulator-gated half runs them on the built ROM (skipped without the
built ROM or the mGBA shim preloaded, like tests/test_atlas_codec.py)."""
import os
import sys

import pytest
from PIL import Image

TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools")
sys.path.insert(0, TOOLS)
import screencheck  # noqa: E402

PLATE = (16, 33, 82)  # dialog-box background; the apex plate is light, painted per cell


def _blank():
    return Image.new("RGB", (240, 160), PLATE)


def _paint(img, box, color, rows=None):
    px = img.load()
    bx, by, bw, bh = box
    for y in range(by, by + (bh if rows is None else rows)):
        for x in range(bx, bx + bw):
            px[x, y] = color


def test_apex_predicate_passes_when_the_apex_row_carries_ink():
    img = _blank()
    for box in screencheck.APEX_CELLS:
        _paint(img, box, (206, 198, 206))  # light plate
        _paint(img, (box[0] + 2, box[1], 4, 1), (16, 16, 16))  # the 00111100 apex run
    ok, _ = screencheck.apex_verdict(img)
    assert ok


def test_apex_predicate_fails_on_apexless_cells():
    """The re-reported defect class: legs-only cells, apex row empty."""
    img = _blank()
    for box in screencheck.APEX_CELLS:
        _paint(img, box, (206, 198, 206))  # plate, no ink at all
    ok, _ = screencheck.apex_verdict(img)
    assert not ok


def test_data_d_predicate_passes_on_the_full_D():
    """Pass 127 state: top bar + right stem ink, D interior (wedge box) clean."""
    img = _blank()
    _paint(img, (112, 48, 16, 16), (206, 198, 206))  # light options plate
    _paint(img, screencheck.D_TOPBAR_BOX, (16, 16, 16))
    _paint(img, screencheck.RIGHTSTEM_BOX, (16, 16, 16))
    ok, _ = screencheck.data_d_verdict(img)
    assert ok


def test_data_d_predicate_fails_on_the_partial_D_with_no_right_stem():
    """The pass-125 state the D fix addresses: top bar ink, right stem missing."""
    img = _blank()
    _paint(img, (112, 48, 16, 16), (206, 198, 206))
    _paint(img, screencheck.D_TOPBAR_BOX, (16, 16, 16))
    ok, _ = screencheck.data_d_verdict(img)
    assert not ok


def test_data_d_predicate_fails_on_the_stray_mouth_wedge():
    """The pass-80 defect: mouth tile stamped into the D's interior."""
    img = _blank()
    _paint(img, (112, 48, 16, 16), (206, 198, 206))
    _paint(img, screencheck.D_TOPBAR_BOX, (16, 16, 16))
    _paint(img, screencheck.RIGHTSTEM_BOX, (16, 16, 16))
    _paint(img, screencheck.WEDGE_BOX, (16, 16, 16))
    ok, _ = screencheck.data_d_verdict(img)
    assert not ok


def test_data_d_predicate_fails_when_the_top_bar_is_gone():
    img = _blank()
    _paint(img, (112, 48, 16, 16), (206, 198, 206))
    _paint(img, screencheck.RIGHTSTEM_BOX, (16, 16, 16))
    ok, _ = screencheck.data_d_verdict(img)
    assert not ok


def test_rename_tick_predicate_fails_on_the_leftover_jp_tick():
    """The pass-128 defect: leftover JP glyph ink right of RENAME must not pass."""
    img = _blank()
    _paint(img, (112, 23, 16, 9), (206, 198, 206))  # light options plate
    _paint(img, screencheck.TICK_BOX, (16, 16, 16))
    ok, _ = screencheck.rename_tick_verdict(img)
    assert not ok


def test_rename_tick_predicate_passes_on_a_clean_band():
    img = _blank()
    _paint(img, (112, 23, 16, 9), (206, 198, 206))
    ok, _ = screencheck.rename_tick_verdict(img)
    assert ok


def test_speaker_cyan_predicate_fails_on_a_wrong_colored_name():
    """Yellow/white name pixels in the band must not pass the cyan assertion."""
    img = _blank()
    _paint(img, (20, 110, 30, 8), (255, 255, 0))  # yellow name
    _paint(img, (24, 118, 20, 3), (255, 255, 255))  # white shadow
    ok, _ = screencheck.speaker_cyan_verdict(img)
    assert not ok


def test_speaker_cyan_predicate_passes_on_a_cyan_name():
    img = _blank()
    _paint(img, (20, 110, 30, 8), (0, 255, 255))  # cyan name (the JP accent)
    ok, _ = screencheck.speaker_cyan_verdict(img)
    assert ok


def test_classroom_speaker_predicate_fails_on_a_white_name():
    """The pass-124 residual: white label ink must not pass the accent assertion."""
    img = _blank()
    _paint(img, screencheck.CLASSROOM_NAME_BOX, (255, 255, 255))
    ok, _ = screencheck.classroom_speaker_verdict(img)
    assert not ok


def test_classroom_speaker_predicate_passes_on_an_accent_name():
    """Pass 126 fix: cyan (override bank) or yellow (raw bank) label ink passes."""
    img = _blank()
    _paint(img, screencheck.CLASSROOM_NAME_BOX, (0, 255, 255))
    ok, _ = screencheck.classroom_speaker_verdict(img)
    assert ok


ROM = "build/Hikaru no Go (English).gba"
if not os.path.exists(ROM):
    pytest.skip("needs the built ROM", allow_module_level=True)


def _shoot(name):
    """Emulator half: skipped without the shim preloaded. An exec-time re-exec inside
    a live pytest session truncates the run, so the env marker gates, not the import."""
    if "LD_PRELOAD" not in os.environ:
        pytest.skip("needs tools/mgba-build/mgba-shim.so (see tools/mgba_run.py)")
    return screencheck.shoot(ROM, name)


def test_options_apex_passes_on_the_build():
    ok, detail = screencheck.apex_verdict(_shoot("options_apex"))
    assert ok, detail


def test_speaker_cyan_samples_a_band_that_holds_the_name_on_the_build():
    """Geometry check, hue-independent: the sampled band must contain name ink on a
    real frame (whatever hue the build ships), or the predicate samples nothing."""
    img = _shoot("speaker_cyan").convert("RGB")
    px = img.load()
    bx, by, bw, bh = screencheck.NAME_BOX
    ink = sum(1 for y in range(by, by + bh) for x in range(bx, bx + bw) if px[x, y] != PLATE)
    assert ink > 0, "name band holds no ink - the box no longer covers the speaker name"