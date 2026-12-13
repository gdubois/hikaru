"""Pass-145 options-plate geometry invariants.

The painter (tools/gfx_options_p145.py) re-splits the ERASE DATA word over a
y53 window (36 px row pitch), deletes the word-width dither band under
RENAME/END, and trims the ERASE bar stack from 3 dither rows to the 1 px cyan
line. The fixture is synthetic: map cells, tile bytes and the linear ROM slot
are all built here, so nothing depends on a build image or a VRAM dump.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import gfx_options_p142 as p142  # noqa: E402
import gfx_options_p145 as p145  # noqa: E402

TOP_COLS = range(8, 20)
BOT_COLS = range(8, 20)   # word columns; cols 20-23 are blank tail fillers
BAR_COLS = range(7, 26)
RN_COLS = range(8, 17)


def _enc(g):
    return p145.encode(g)


def _fixture():
    """(rom, vram) with synthetic old tiles: tick+ink top, band bottom, 3-dither bar."""
    vram = bytearray(98304)
    rom = bytearray(p145.CBASE + 0x100 * 32)
    ticks = [(0, 2, 13), (0, 3, 12), (1, 2, 13), (1, 3, 12),
             (2, 2, 13), (2, 3, 12), (3, 3, 12), (4, 3, 12)]
    old = {}
    for col in TOP_COLS:
        idx = 0x80 + col
        g = [[0] * 8 for _ in range(8)]
        for r, c, v in ticks:
            g[r][c] = v
        for r in range(1, 8):  # old word ink, off the tick columns
            for c in (0, 1, 5, 6, 7):
                g[r][c] = 1
        old[idx] = g
    for col in BOT_COLS:
        idx = 0xA0 + col
        g = [[0] * 8 for _ in range(8)]
        for r in range(6):
            g[r][0] = 1
        g[6] = [10] * 8  # word-width dither band
        g[7] = [10] * 8
        old[idx] = g
    for col in range(20, 24):  # blank tail fillers stay blank
        old[0xA0 + col] = [[0] * 8 for _ in range(8)]
    for col in BAR_COLS:
        idx = 0xC0 + col
        g = [[0] * 8 for _ in range(8)]
        g[0] = [1, 1, 0, 0, 0, 0, 0, 0]
        g[2] = g[3] = g[4] = [10] * 8  # 3 dither rows: the defect
        g[5] = [8] * 8
        g[6] = [9] * 8
        old[idx] = g
    for row in (3, 12):
        for col in RN_COLS:
            idx = (0xE0 if row == 3 else 0xF0) + col
            g = [[0] * 8 for _ in range(8)]
            for r in range(6):
                g[r][1] = 1
            g[6] = [10] * 8
            g[7] = [10] * 8
            old[idx] = g
    for row, cols in ((6, TOP_COLS), (7, BOT_COLS), (8, BAR_COLS),
                      (3, RN_COLS), (12, RN_COLS)):
        for col in cols:
            idx = {6: 0x80, 7: 0xA0, 8: 0xC0, 3: 0xE0, 12: 0xF0}[row] + col
            ent = p145.MAPBASE + row * 64 + col * 2
            vram[ent:ent + 2] = idx.to_bytes(2, "little")
            vram[p145.CHARBASE + idx * 32:p145.CHARBASE + idx * 32 + 32] = _enc(old[idx])
            rom[p145.CBASE + idx * 32:p145.CBASE + idx * 32 + 32] = _enc(old[idx])
    return bytes(rom), bytes(vram), old


def _paint():
    rom, vram, old = _fixture()
    rows, warn = p145.paint(rom, vram)
    assert warn == [], f"linear/VRAM divergence on synthetic fixture: {warn}"
    new = {}
    for off, o, n in rows:
        idx = (off - p145.CBASE) // 32
        assert (off - p145.CBASE) % 32 == 0
        assert o == _enc(old[idx]).hex(), "old side of a stage row is not the ROM bytes"
        new[idx] = p145.grid(bytes.fromhex(n))
    return new, old


def test_word_window_starts_at_y53_not_y49():
    """ERASE DATA glyph 0 top row lands at y53: top tile rows 5-7 carry it."""
    new, _ = _paint()
    bm = p142.render(p145.WORD, p145.WX, p145.WY)
    for col in TOP_COLS:
        g = new[0x80 + col]
        win = p145.window(bm, col, p145.TOP_Y)
        for r in range(5, 8):
            assert g[r] == win[r], (col, r)
    # glyph height 13: rows 5-7 (top) + 0-7 (bottom) + 0-1 (bar) = y53..y65
    ink_top = next(r for r in range(8) if 1 in new[0x80 + 8][r])
    assert 48 + ink_top == 53, ink_top


TICK_CELLS = {(0, 2), (0, 3), (1, 2), (1, 3), (2, 2), (2, 3), (3, 3), (4, 3)}


def test_tick_kept_ink_moved():
    """Top rows 0-4 keep only the tick decoration; old word ink is gone."""
    new, old = _paint()
    for col in TOP_COLS:
        g, o = new[0x80 + col], old[0x80 + col]
        for r in range(5):
            for c in range(8):
                if (r, c) in TICK_CELLS:
                    assert g[r][c] == o[r][c], (col, r, c)
                else:
                    assert g[r][c] == 0, (col, r, c)


def test_band_rows_removed_under_rename_and_end():
    new, old = _paint()
    for base in (0xE0, 0xF0):
        for col in RN_COLS:
            g, o = new[base + col], old[base + col]
            assert g[6] == [0] * 8 and g[7] == [0] * 8
            for r in range(6):
                assert g[r] == o[r], (base, col, r)


def test_erase_bottom_has_no_dither_band():
    new, _ = _paint()
    for col in BOT_COLS:
        for r in range(8):
            assert all(v in (0, 1) for v in new[0xA0 + col][r]), (col, r)


def test_bar_stack_trimmed_to_one_dither_line():
    """Rows 2-3 cleared; the kept row 4 dither is the 1 px cyan line above blue."""
    new, old = _paint()
    for col in BAR_COLS:
        g, o = new[0xC0 + col], old[0xC0 + col]
        assert g[2] == [0] * 8 and g[3] == [0] * 8
        assert g[4] == o[4], col          # 1 px cyan line kept
        assert g[5] == o[5] and g[6] == o[6] and g[7] == o[7], col