"""The gfx_dlgnames.tsv rows must swap real palette words in the base JP ROM."""
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TSV = os.path.join(REPO, "patches", "gfx_dlgnames.tsv")
BASE_ROM = os.path.join(REPO, "rom", "Hikaru no Go (Japan).gba")


def _rows():
    with open(TSV, encoding="utf-8") as fh:
        return [r.rstrip("\n").split("\t") for r in fh
                if r.strip() and not r.startswith("#")]


def test_rows_swap_in_place_words():
    for off, old, new in _rows():
        assert len(old) == len(new) == 4, "row %s not a 16-bit word" % off
        assert old != new, "row %s paints nothing" % off
        if not os.path.exists(BASE_ROM):
            break
        rom = open(BASE_ROM, "rb").read()
        assert rom[int(off):int(off) + 2].hex() == old, "row %s old bytes drift" % off


def test_dialog_bank_copies_carry_the_name_entries():
    """The four raw dialog-bank tables all carry entry 8 = teal, entry 9 = cyan,
    entry 3 = white; a row set that loses one copy leaves one scene cyan."""
    if not os.path.exists(BASE_ROM):
        import pytest
        pytest.skip("base rom absent")
    rom = open(BASE_ROM, "rb").read()
    for base in (0x067558, 0x067578, 0x067598, 0x0FFD84):
        words = [rom[base + 2 * i] | (rom[base + 2 * i + 1] << 8) for i in range(16)]
        assert words[3] == 0x7FFF and words[8] == 0x6308 and words[9] == 0x7FEC, \
            "dialog bank at %06X drifted" % base