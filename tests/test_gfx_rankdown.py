"""The rank-DOWN bubble rows must stay in step with the painter, and the paint must be
ink-only: bubble outline, tail, body and transparency keep their JP bytes, and no kana
stroke index survives. Same chunky 4bpp row-major 8x8 block as the rank-up twin
(docs/re/graphics.md §Rank-up banner, pass 55/56), so the round-trip assert proves the
codec even though the scene only renders behind a scratch-ROM pointer poke."""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
from gfx_labels import block_get, block_put                                  # noqa: E402
from gfx_rankdown import BODY, H, LEFT, OBJS, RIGHT, W, kana, paint, rows, strip_get  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TSV = os.path.join(ROOT, "patches", "gfx_rankdown.tsv")
JP = os.path.join(ROOT, "rom", "Hikaru no Go (Japan).gba")


def tsv_rows():
    return [r.rstrip("\n").split("\t") for r in open(TSV, encoding="utf-8")
            if r.strip() and not r.startswith("#")]


def stub(rows_tsv, col):
    """A ROM image carrying one column of the stage, so the painter runs on it."""
    rom = bytearray(LEFT + 64 * H // 2)
    for off, old, new in rows_tsv:
        rom[int(off):int(off) + len(new) // 2] = bytes.fromhex(new if col else old)
    return rom


def test_two_rows_in_place_and_in_our_order():
    rs = tsv_rows()
    assert len(rs) == len(OBJS) == 2
    for (off, old, new), (o, w) in zip(rs, OBJS):
        assert int(off) == o, "row offset drift"
        assert len(old) == len(new) == w * H, "row %X is not an in-place swap" % o
        assert old != new, "row %X paints nothing" % o


def test_old_bytes_are_untouched_japanese_art():
    if not os.path.exists(JP):
        pytest.skip("rom/ not present (gitignored input; see README)")
    jp = open(JP, "rb").read()
    for off, old, _ in tsv_rows():
        off = int(off)
        assert bytes.fromhex(old) == jp[off:off + len(old) // 2], \
            "row %X old bytes are not the JP bubble (no text stage may touch it)" % off


def test_chunky_round_trip_is_the_rom_codec():
    """Decoding and re-encoding the JP blocks byte-identically is the proof the stage
    writes chunky 4bpp, row-major 8x8, low nibble = left pixel."""
    rom = stub(tsv_rows(), 0)
    for off, w in OBJS:
        img = block_get(rom, off, w, H, "chunky")
        assert block_put(img, w, H, "chunky") == rom[off:off + w * H // 2]


def test_painter_reproduces_the_shipped_new_bytes():
    rs = tsv_rows()
    assert [(o, old, new) for o, old, new in rows(stub(rs, 0))] == \
        [(int(o), old, new) for o, old, new in rs]


def test_only_the_kana_ink_changes():
    rs = tsv_rows()
    jp_img, en_img = strip_get(stub(rs, 0)), strip_get(stub(rs, 1))
    cleared, inked = paint(list(jp_img))
    assert len(cleared) == 617 and len(inked), "the JP kana or the English ink vanished"
    assert min(jp_img[p] for p in cleared) == 1, "no JP stroke ink in the erased set"
    kana_px, ink = set(cleared), set(inked)
    for p, (a, b) in enumerate(zip(jp_img, en_img)):
        if p in ink:
            assert b == 1 and (a == BODY or p in kana_px), \
                "ink at %d,%d is off the bubble body" % (p % W, p // W)
        elif p in kana_px:
            assert b == BODY, "cleared kana pixel %d,%d not filled with body" % (p % W, p // W)
        else:
            assert a == b, "canvas pixel %d,%d (outline/tail/body) repainted" % (p % W, p // W)
    assert [p for p, v in enumerate(en_img) if 0 < v <= 4] == inked, \
        "JP kana stroke ink survived, or English ink was not the only new ink"


def test_the_block_outside_our_rows_is_untouched():
    """The record's art field addresses an `HG` container header (0x500704+0x20, magic
    `48 47`, byte-identical to the up-bubble's at 0x4FFAE4) followed by the 96 canvas
    tiles: the header and every tile the kana do not reach must keep their JP bytes."""
    if not os.path.exists(JP):
        pytest.skip("rom/ not present (gitignored input; see README)")
    jp = open(JP, "rb").read()
    rom = bytearray(jp)                        # stage it the way build.py applies it
    ours = set()
    for off, old, new in tsv_rows():
        assert jp[int(off):int(off) + len(old) // 2] == bytes.fromhex(old)
        rom[int(off):int(off) + len(new) // 2] = bytes.fromhex(new)
        ours.update(range(int(off), int(off) + len(old) // 2, 32))
    changed = [off for off in range(0x500704, 0x501324, 32)
               if rom[off:off + 32] != jp[off:off + 32]]
    assert all(off in ours for off in changed), "header or a tile outside our rows repainted"
    assert len(changed) == 34, "the paint spread over %d tiles, not the 34 kana reach" % len(changed)
    assert jp[0x500704:0x500706] == jp[0x4FFAE4:0x4FFAE6] == b"HG", "art field is not an HG block"
