"""bgmap.py (tools/bgmap.py): the VRAM clamp and the BG map-base formula.

Pass 104's decode read mGBA's VRAM for 0x20000 bytes - 0x8000 of host-process heap - and
computed a layer's map base as ``0x18000 + (BGCNT bits 8-9) * 0x800``. Both are wrong:
mGBA's VRAM is 0x18000 (GBA SIZE_VRAM), and BGCNT ScreenBase is bits 8-12 (5 bits) which
mGBA's software renderer maps to ``vram[ScreenBase << 11]`` (video-software.c:784), i.e.
``ScreenBase * 0x800`` - always inside VRAM, never masked to 2 bits. These are the tool's
own constants and the hardware formula, not a game table.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import bgmap  # noqa: E402  (pure unit half; the CLI half is behind main())


def test_vram_read_is_clamped_to_real_vram():
    # mGBA exposes 96KB; a larger read decodes host heap (the pass-104 bug).
    assert bgmap.VRAM_SIZE == 0x18000


def test_map_base_matches_the_mgba_screenbase_formula():
    # The options frame's BGCNTs (pass 104): BG0 0x1C01, BG1 0x1D0E, BG2 0x1E83.
    assert bgmap.map_base(0x1C01) == 0xE000   # BG0, ScreenBase 28
    assert bgmap.map_base(0x1D0E) == 0xE800   # BG1 (the bar layer), ScreenBase 29
    assert bgmap.map_base(0x1E83) == 0xF000   # BG2 (font), ScreenBase 30


def test_map_base_uses_all_five_screenbase_bits():
    # ScreenBase is bits 8-12; the old bits-8-9 mask collapsed 29 -> 1 and 31 -> 3.
    assert bgmap.map_base(29 << 8) == 29 * 0x800
    assert bgmap.map_base(31 << 8) == 31 * 0x800


def test_map_base_always_lands_inside_vram():
    # Every ScreenBase value 0-31 must give a base within the 0x18000-byte VRAM.
    for sbb in range(32):
        assert 0 <= bgmap.map_base(sbb << 8) < bgmap.VRAM_SIZE