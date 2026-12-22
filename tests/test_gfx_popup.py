"""The beginner pop-up rows must stay in step with the painter."""
import os
import struct

import pytest

import _boot  # noqa: F401
from gfx_popup import RECORDS, TILE, build_rows, entry_data, owned_ranges, paint_entry, split_text  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TSV = os.path.join(ROOT, "patches", "gfx_popup.tsv")
JP_ROM = os.path.join(ROOT, "rom", "Hikaru no Go (Japan).gba")


def jp_rom_bytes():
    if not os.path.exists(JP_ROM):
        pytest.skip("rom/ not present (gitignored input; see README)")
    return open(JP_ROM, "rb").read()


def rows():
    return [r.rstrip("\n").split("\t") for r in open(TSV, encoding="utf-8")
            if r.strip() and not r.startswith("#")]


def free_entries(rom, off, owned):
    data_start, entries = entry_data(rom, off)
    return [(e, s) for e, s in entries
            if not any(c < data_start + e + s and data_start + e < d
                       for c, d in owned)]


def test_popup_rows_match_the_painter():
    rom = bytearray(jp_rom_bytes())
    expected, _ = build_rows(rom, owned_ranges())
    assert ["\t".join(r) for r in rows()] == expected


def test_popup_rows_never_overlap_another_stage():
    owned = owned_ranges()
    for off, _old, _new in rows():
        assert not any(c <= int(off) < d for c, d in owned)


def test_popup_wordings_fit_their_entries():
    rom = jp_rom_bytes()
    owned = owned_ranges()
    for _, off, text in RECORDS:
        free = free_entries(rom, off, owned)
        if not free:
            continue  # served by an earlier stage's painting
        # screen order is last-entry-first (right-to-left in ROM order)
        assert "".join(reversed(split_text(text, free))) == text
        # every entry's share stays inside its tile width at pitch 11
        for (_, size), share in zip(free, split_text(text, free)):
            width = (size // 32 // 2) * 8
            assert (len(share) - 1) * 11 + 10 <= width, (hex(off), share)
            assert set(share) <= set("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .-,/?")


def test_popup_rows_never_touch_headers_or_icon_records():
    rom = jp_rom_bytes()
    text_offsets = set()
    for _, off, _ in RECORDS:
        data_start, entries = entry_data(rom, off)
        for eoff, size in entries:
            text_offsets.update(range(data_start + eoff, data_start + eoff + size))
    for off, old, new in rows():
        assert len(old) == len(new)
        assert int(off) in text_offsets
