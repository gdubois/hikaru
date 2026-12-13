"""Pass 143 gate for tools/gfx_nameentry8.py (the parked halfwidth name-entry set).

Two bug classes worth catching, both user-visible at the keypad:

* row table - an offset/stride/endianness slip moves every letter to the wrong key
  (type A, get B), a dropped cell blanks a key, and a wrong SPACE set makes a key
  untypeable. The test re-derives all 105 cells from the base ROM by a second route
  (manual BE16 split + unicodedata) and pins the grid anchors and the row stride.
* code table - an edit whose old bytes no longer match the ROM would patch nothing
  at run time while the TSV still claims a landing; each old slice is drift-checked
  against the base ROM here, and no row may be a no-op (new == old).
"""
import os
import struct
import subprocess
import sys
import unicodedata

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROWS_TSV = os.path.join(ROOT, "work", "gfx", "p143", "nameentry_8char.tsv")
CODE_TSV = os.path.join(ROOT, "work", "gfx", "p143", "nameentry_8char_code.tsv")
ROM = os.path.join(ROOT, "rom", "Hikaru no Go (Japan).gba")

ROW_OFF, ROWS, COLS = 0x6811C, 7, 15
SPACE = {0x8140, 0x81F4, 0x8199, 0x8445, 0x81A8, 0x81A9}
PUNCT = {0x8166: 0x27, 0x8168: 0x22}


@pytest.fixture(scope="module", autouse=True)
def _regen():
    """Regenerate the parked stage TSVs from the base ROM so the gate reads today's
    generator output, not a stale scratch copy."""
    if not os.path.exists(ROM):
        pytest.skip("base ROM absent")
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "gfx_nameentry8.py")],
                   check=True, capture_output=True)


def _rom():
    if not os.path.exists(ROM):
        pytest.skip("base ROM absent")
    return open(ROM, "rb").read()


def _rows():
    out = []
    for line in open(ROWS_TSV, encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        off, old, new = line.rstrip("\n").split("\t")
        out.append((int(off), old, new))
    return out


def test_row_table_covers_grid_in_order():
    rom = _rom()
    rows = _rows()
    offsets = [off for off, _, _ in rows]
    want = [ROW_OFF + i * 2 for i in range(ROWS * COLS)]
    assert offsets == want, "row table must walk 7x15 cells in row-major order"
    assert len(set(offsets)) == len(offsets)
    for off, old, _ in rows:
        assert rom[off:off + 2].hex() == old, "stale old bytes at 0x%X" % off


def test_row_table_bytes_rederived():
    rom = _rom()
    for off, _, new in _rows():
        hi, lo = rom[off], rom[off + 1]          # independent BE16 split
        value = (hi << 8) | lo
        if value in SPACE:
            want = 0x20
        elif value in PUNCT:
            want = PUNCT[value]
        else:
            s = bytes([hi, lo]).decode("cp932")
            n = unicodedata.normalize("NFKC", s)
            assert len(n) == 1 and n.isascii() and n.isprintable(), \
                "cell 0x%X (%#04x) has no halfwidth glyph and is not in SPACE/PUNCT" % (off, value)
            want = ord(n)
        assert new == "00%02x" % want, "cell 0x%X types 0x%s, expected 0x%02x" % (off, new, want)


def test_row_table_keeps_keypad_anchors():
    rows = _rows()
    by_off = {off: new for off, _, new in rows}
    # row 0 cols 0-6 are the A-G block; row stride is 15 cells = 30 bytes.
    assert [by_off[ROW_OFF + c * 2] for c in range(7)] == \
        ["00%02x" % b for b in b"ABCDEFG"]
    # row 1 starts at H: the stride check that catches a 14-cell row walk
    assert by_off[ROW_OFF + 15 * 2] == "0048"
    # the fullwidth space cell types a space, not a glyph byte
    assert by_off[ROW_OFF + 7 * 2] == "0020"


def test_code_table_drift_and_non_noop():
    rom = _rom()
    seen = set()
    for line in open(CODE_TSV, encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        off, old, new = line.rstrip("\n").split("\t")
        off = int(off)
        assert off not in seen, "duplicate code edit at 0x%X" % off
        seen.add(off)
        oldb, newb = bytes.fromhex(old), bytes.fromhex(new)
        assert rom[off:off + len(oldb)].hex() == old, \
            "code row 0x%X: ROM has %s, TSV claims %s" % (off, rom[off:off + len(oldb)].hex(), old)
        assert oldb != newb, "code row 0x%X is a no-op" % off