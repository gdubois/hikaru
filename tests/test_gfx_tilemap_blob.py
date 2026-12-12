"""gfx_tilemap_blob.py is the pass-137 verdict tool: it decodes the options-screen
BG1 tilemap (VRAM 0xE800, 32x32 u16 cells) and matches each populated row against the
ROM to prove the map is a verbatim "blob" the game copies in at runtime. That verdict
is what makes a wrong tile index a patchable blob cell (no code hook), so the matching
contract is load-bearing: a row's non-blank run must be a verbatim little-endian u16
slice of the ROM window, blanks may be re-inserted, and the tile index is the low 10
bits of a cell (palette/attr bits ignored). These tests pin that against a synthetic
ROM+VRAM so a slip regresses here, not on the options plate.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
from gfx_tilemap_blob import decode_cells, find_all, longest_run, match_all, match_row  # noqa: E402

MAP = 0x100
COLS = 8


def _vram(rows_cells):
    """rows_cells: list of per-row cell lists -> a VRAM bytearray with the map at MAP."""
    flat = [v for row in rows_cells for v in row]
    body = struct.pack("<%dH" % len(flat), *flat)
    return bytearray(MAP) + bytearray(body)


def test_decode_cells_reads_u16_grid_at_map_offset():
    vram = _vram([[0, 0, 5, 6, 7, 8, 0, 0], [1, 2, 0, 0, 0, 0, 0, 0]])
    cells = decode_cells(vram, MAP, rows=2, cols=COLS)
    assert cells == [0, 0, 5, 6, 7, 8, 0, 0, 1, 2, 0, 0, 0, 0, 0, 0]


def test_longest_run_widest_span_ignores_attr_bits():
    # 0x8000 is attr-only -> tile 0 -> blank; 0x8005 -> tile 5 -> non-blank.
    assert longest_run([0, 0, 5, 6, 7, 8, 0, 0]) == (2, 5)
    assert longest_run([0x8000, 0x8005, 0x8006, 0x8000, 9, 9, 9, 9]) == (4, 7)
    assert longest_run([0, 0, 0, 0, 0, 0, 0, 0]) == (-1, -1)

def test_match_row_run_is_verbatim_rom_slice(tmp_path):
    # ROM holds tiles 5,6,7,8 back-to-back at 0x300; the VRAM row embeds them with
    # blanks re-inserted on both sides -> a RUN (not FULL) match. This is the
    # blob-derived verdict: the cells exist in the ROM, so re-pointing one is a patch.
    # 0xFF filler so the blank padding is genuinely absent -> only the RUN matches.
    rom = bytearray(b"\xff" * 0x400)
    rom[0x300:0x308] = struct.pack("<4H", 5, 6, 7, 8)
    vram = _vram([[0, 0, 5, 6, 7, 8, 0, 0]])
    cells = decode_cells(vram, MAP, rows=1, cols=COLS)
    m = match_row(cells[0:COLS], rom, 0x200, 0x400)
    assert m["run"] == [0x300]
    assert m["run_cols"] == (2, 5)
    assert m["tiles"] == [5, 6, 7, 8]
    assert m["full"] == []  # the blank padding is not in the ROM


def test_match_row_misses_when_run_absent_and_blank_rows_skipped(tmp_path):
    rom = bytearray(0x400)  # nothing embedded: every run misses
    vram = _vram([[0, 0, 5, 6, 7, 8, 0, 0], [0] * COLS])
    cells = decode_cells(vram, MAP, rows=2, cols=COLS)
    m = match_row(cells[0:COLS], rom, 0x200, 0x400)
    assert m["run"] == []
    # The all-blank second row is dropped by match_all, so only row 0 is reported.
    out = match_all(cells, rom, 0x200, 0x400, rows=2, cols=COLS)
    assert [r for r, _ in out] == [0]


def test_find_all_overlaps_advance_by_one():
    rom = bytearray(b"abab")
    assert find_all(b"ab", rom, 0, len(rom)) == [0, 2]