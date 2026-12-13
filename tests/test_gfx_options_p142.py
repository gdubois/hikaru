"""Pass-142 options-panel painter invariants.

The painter (tools/gfx_options_p142.py) repaints the ERASE DATA word, clears
stray fragments and fills the RENAME dither hole. A regression here shows on
screen as a garbled word (window misaligned against the font), a word painted
over RENAME's tiles, or a tail filler that paints art instead of plate. The
stage rows themselves are folded into the shipped stages by gfx_supersede, so
the invariants are pinned at the painter's pure functions and cell maps.
"""
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import gfx_options_p142 as p142  # noqa: E402

# tiles the RENAME screen shares with the word band: they stay RENAME-only, the
# word cells repoint away from them (pass-142 report item 1); the tail fillers
# are unreferenced blank pool tiles, never painted by the word window.
RENAME_SHARED = {0x68, 0x69, 0x6B}
FILLERS = {0x55, 0x56, 0x81, 0x87}


def test_grid_encode_roundtrip():
    g = [[(r * 8 + c) % 16 for c in range(8)] for r in range(8)]
    assert p142.grid(p142.encode(g)) == g


def test_top_window_matches_font():
    """A fresh top tile's rows 1-7 are exactly the word's glyph rows 0-6."""
    bm = p142.render(p142.WORD, p142.WX, p142.WY)
    blank = [[0] * 8 for _ in range(8)]
    for c in p142.TOP_CELLS:
        g = p142.word_tile(blank, c, True, keep=False)
        for r in range(1, 8):
            for cc in range(8):
                x, y = 8 * c + cc, p142.WY + r - 1
                exp = 1 if bm.get(x, {}).get(y, 0) else 0
                assert g[r][cc] == exp, (c, r, cc)
        assert g[0] == [0] * 8  # the old stray zone is cleared, not repainted


def test_bottom_window_and_dither():
    bm = p142.render(p142.WORD, p142.WX, p142.WY)
    dither = [3, 3, 3, 3, 3, 3, 3, 3]
    blank = [[0] * 8 for _ in range(8)]
    g = p142.word_tile(blank, 12, False, dither=True, dither_row=dither)
    for r in range(6):
        for cc in range(8):
            x, y = 8 * 12 + cc, p142.WY + 7 + r
            exp = 1 if bm.get(x, {}).get(y, 0) else 0
            assert g[r][cc] == exp, (r, cc)
    assert g[6] == dither and g[7] == dither
    g2 = p142.word_tile(blank, 21, False, dither=False)
    assert g2[6] == [0] * 8 and g2[7] == [0] * 8  # no band past the word width


def test_word_never_paints_rename_shared_tiles():
    """Composition rule: the word repaints no RENAME-shared tile; shared tiles
    stay RENAME-only because the word cells repoint away from them."""
    painted = set(p142.TOP_CELLS.values()) | set(p142.BOT_MAP.values())
    painted.add(p142.TOP_B18)
    assert not (painted & RENAME_SHARED), [hex(i) for i in painted & RENAME_SHARED]
    assert set(p142.BOT_MAP[c] for c in (20, 21, 22, 23)) == FILLERS




def test_blob_repoints_land_on_the_cell_maps():
    """The tilemap repoints rewrite exactly the mapped cells, old side kept."""
    blob = bytearray(32)
    for c, old in p142.BOT_OLD.items():
        blob[(c - 8) * 2:(c - 8) * 2 + 2] = struct.pack("<H", old)
    rom = bytearray(4096)
    rom[64:64 + 32] = blob
    cells = [(c, p142.BOT_OLD[c], p142.BOT_MAP[c]) for c in sorted(p142.BOT_MAP)]
    rows = []
    done = p142.blob_rows(rom, 64, cells, rows)
    assert done == [(c, new) for c, _, new in cells]
    for (c, old, new), (off, o, n) in zip(cells, rows):
        assert off == 64 + (c - 8) * 2
        assert struct.unpack("<H", bytes.fromhex(n))[0] & 0x3FF == new
        assert struct.unpack("<H", bytes.fromhex(o))[0] & 0x3FF == old
    # a cell whose map moved under us must abort, not repoint blind
    rom[64:66] = struct.pack("<H", 0x123)
    try:
        p142.blob_rows(rom, 64, cells, [])
    except AssertionError:
        pass
    else:
        raise AssertionError("mismatched map cell accepted")


def test_tail_fillers_paint_blank():
    """Vacated word-tail cells take pool tiles that paint blank rows 0-5."""
    blank = [[0] * 8 for _ in range(8)]
    for c in (20, 21, 22, 23):
        g = p142.word_tile(blank, c, False, dither=False)
        for r in range(6):
            assert g[r] == [0] * 8, (c, r)