"""gfx_wordmap.py turns a sentinel.py log into the OFF-x-y tile map that
gfx_bandtext --tiles-map consumes, and decodes each tile so glyph defects are
visible on screen. The map's column order and its filters are the contract the
painter relies on: pass 133 shipped a map in x-y-off order and the painter
mis-attributed every cell. These tests pin that order, the y/x window filter and
the ink-only switch against a synthetic ROM, so a slip regresses here and not on
the options plate.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
from gfx_wordmap import art, main, parse_sentinel  # noqa: E402


def test_parse_sentinel_reads_offset_box_and_px(tmp_path):
    log = tmp_path / "sentinel.log"
    log.write_text(
        "0x3C1E64 +0x    20     64 px  bbox (136, 128, 144, 136)\n"
        "not a tile line\n"
        "0x3C1FA4 +0x    20     51 px  bbox (136, 112, 144, 120)\n",
        encoding="utf-8")
    assert parse_sentinel(str(log)) == [
        (0x3C1E64, 136, 128, 144, 136, 64),
        (0x3C1FA4, 136, 112, 144, 120, 51),
    ]


def test_art_marks_ink_dither_and_blank():
    grid = [[0] * 8 for _ in range(8)]
    grid[0][0] = 1   # index-1 ink
    grid[3][4] = 5   # a dither grey: non-zero, not ink
    rows = art(grid)
    assert rows[0][0] == "#"
    assert rows[3][4] == "+"
    assert rows[7][7] == "."


def _synthetic_rom(tmp_path):
    """Four tiles 32B apart: A inked, B blank, C inked, D inked but off the y window.

    A tile is 32 bytes of 4bpp chunky data; byte 4r + c//2 holds pixels (r, 2*(c//2))
    and (r, 2*(c//2)+1) with the low nibble on the even column, so a single 0x01
    byte decodes to grid[0][0] == 1 (ink) and an all-zero tile is blank (jp_ink 0).
    """
    rom = bytearray(0x1200)
    rom[0x1000] = 0x01   # A: inked
    # B at 0x1020 stays all zero: blank
    rom[0x1040] = 0x01   # C: inked
    rom[0x1060] = 0x01   # D: inked, but its y0 sits outside the default window
    jp = tmp_path / "jp.gba"
    jp.write_bytes(bytes(rom))
    log = tmp_path / "sentinel.log"
    # bboxes are deliberately asymmetric (x0 != y0) so an x/y swap regresses here
    log.write_text(
        "0x1000 +0x 0 64 px bbox (16, 24, 24, 32)\n"
        "0x1020 +0x 0 64 px bbox (40, 32, 48, 40)\n"
        "0x1040 +0x 0 64 px bbox (24, 40, 32, 48)\n"
        "0x1060 +0x 0 64 px bbox (64, 100, 72, 108)\n",
        encoding="utf-8")
    return str(jp), str(log)


def _read_tsv(path):
    return [line.rstrip("\n").split("\t") for line in open(path, encoding="utf-8") if line.strip()]


def test_tsv_emits_off_x_y_and_honours_the_y_window(tmp_path):
    jp, log = _synthetic_rom(tmp_path)
    out = tmp_path / "map.tsv"
    assert main([log, "--jp", jp, "--tsv", str(out)]) == 0
    rows = _read_tsv(str(out))
    # D (y0=100) is outside the default y window [16, 71]; A, B, C survive, sorted by y0.
    # Column order is off, x0, y0 - the gfx_bandtext --tiles-map contract.
    assert rows == [
        ["4096", "16", "24"],
        ["4128", "40", "32"],
        ["4160", "24", "40"],
    ]


def test_ink_only_drops_blank_tiles(tmp_path):
    jp, log = _synthetic_rom(tmp_path)
    out = tmp_path / "map.tsv"
    assert main([log, "--jp", jp, "--tsv", str(out), "--ink-only"]) == 0
    rows = _read_tsv(str(out))
    # B (0x1020 = 4128) carries no index-1 ink, so --ink-only must drop it.
    assert rows == [
        ["4096", "16", "24"],
        ["4160", "24", "40"],
    ]
    assert "4128" not in [r[0] for r in rows]