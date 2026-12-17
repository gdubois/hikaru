"""Pass-190 root-cause lock for the name-plate storage/reader family (D1/D2/D6/D7).

These tests pin the MEASUREMENTS that root-cause the defect family, not the
desired behaviour (the fix is a coordinated stride-1 + correct-mapping edit that
is intentionally not landed yet - see
docs/passes/pass-190-nameentry-rename-plate-defects.md). They are deterministic
and need no mGBA bindings, so they run green in the plain suite:

  * the grid handler's row cells are STANDARD JIS X 0208 full-width codes
    (``Ａ`` = 0x8260), not the custom ``(0x82, ascii)`` pairs the namewidth
    hook's cave assumes;
  * the hook's ``fw_latin_pair`` therefore returns the SJIS *trail* byte
    (0x8260 -> 0x60 = backtick), not the ASCII code (0x41 = 'A'). That is
    D6 (garbled committed codes) and the wrong-glyph half of D1/D7;
  * the composer that draws the band name reads the buffer as a stride-1
    NUL-terminated string (SWAR zero-search 0x060D5C + copy 0x060DA0 called
    from 0x08025494), while the hook writes stride-2 ``[byte, 0x00]`` per
    char - so the first 0x00 truncates the name to one char (the other half
    of D1/D2/D7).

If a future pass lands the correct mapping or the stride-1 buffer, the mapping
assertions below are the ones to flip to the ASCII values; the row-table and
composer assertions stay valid as long as the cells remain full-width JIS.
"""
import os
import struct
import sys

from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import build_name_width_hook as hook  # noqa: E402

BASE = os.path.join(ROOT, "rom", "Hikaru no Go (Japan).gba")
BUILD = os.path.join(ROOT, "build", "Hikaru no Go (English).gba")

ROW_PTR_TABLE = 0x08145190     # cell-value 0x1AD4C literal pool: row -> cell table
ROW2_TABLE = 0x0806811C        # the row whose col0 is the full-width Ａ cell
COMPOSER = 0x08025494
ZERSEARCH = 0x08060D5C


def _rom_bytes():
    path = BUILD if os.path.exists(BUILD) else BASE
    return open(path, "rb").read()


def _rd(off, n):
    return _rom_bytes()[off - 0x08000000: off - 0x08000000 + n]


def test_row_cells_are_standard_fullwidth_jis():
    """The grid row cells are real JIS X 0208 full-width codes, not (0x82,ascii)."""
    ptr = struct.unpack("<I", _rd(ROW_PTR_TABLE + 8, 4))[0]
    assert ptr == ROW2_TABLE, f"row table moved: {ptr:#x}"
    cell_a = struct.unpack(">H", _rd(ptr, 2))[0]
    assert cell_a == 0x8260, f"Ａ cell is {cell_a:#x}, expected 0x8260 (full-width)"
    # A (0x82, ascii) custom pair would read 0x8241 here; it must NOT.
    assert cell_a != 0x8241


def test_hook_maps_fullwidth_to_trail_byte_not_ascii():
    """fw_latin_pair returns the SJIS trail byte - the D6 root cause."""
    # Ａ (0x8260): hook yields 0x60 (backtick), the wrong glyph; ASCII 'A' is 0x41.
    assert hook.fw_latin_pair(0x8260) == 0x60
    assert hook.fw_latin_pair(0x8260) != 0x41
    # Ｂ (0x8261) -> 0x61 ('a'), not 0x42 ('B').
    assert hook.fw_latin_pair(0x8261) == 0x61
    # ８ (0x8257) -> 0x57 ('W'), not 0x38 ('8').
    assert hook.fw_latin_pair(0x8257) == 0x57
    # A non-0x82 lead (punctuation, e.g. ！ 0x8149) is passed through raw.
    assert hook.fw_latin_pair(0x8149) is None


def test_cave_stores_trail_and_zero_stride2():
    """The emitted cave stores [trail, 0x00] per char (stride-2), the truncator."""
    src = hook.SRC
    # The convert path stores the trail register (r3) at [r2] then a zero at [r2,#1].
    assert "strb r3, [r2]" in src
    assert "strb r3, [r2, #1]" in src
    # i.e. it never consults a JIS->ASCII mapping (no ASCII alnum constants).
    assert "0x41" not in src and "0x30" not in src


def test_composer_reads_stride1_nul_terminated():
    """The band composer copies until NUL (stride-1), so [byte,0x00] truncates."""
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    code = _rd(COMPOSER, 0x90)
    targets = {i.op_str.lstrip("#") for i in md.disasm(code, COMPOSER)
               if i.mnemonic == "bl"}
    assert f"{ZERSEARCH:#x}" in targets, (
        "composer 0x08025494 no longer calls the zero-search 0x060D5C "
        f"(bl targets: {sorted(targets)})")