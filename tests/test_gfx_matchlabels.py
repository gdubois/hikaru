"""The match-setup / link-menu label rows must stay in step with the painter."""
import os
import pytest
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
from gfx_matchlabels import (FILL, OUTLINE, POSITIONS, RECORDS, TILE, WHITE,  # noqa: E402
                             block, tile_xy)

TSV = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "patches", "gfx_matchlabels.tsv")
JP_ROM = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                      "rom", "Hikaru no Go (Japan).gba")


def jp_rom_bytes():
    if not os.path.exists(JP_ROM):
        pytest.skip("rom/ not present (gitignored input; see README)")
    return open(JP_ROM, "rb").read()


def cells(rec):
    """tile index -> canvas (x, y), with the canvas origin of the record's blocks."""
    xy = tile_xy(rec[3])
    ox = min(x for x, _ in xy.values())
    oy = min(y for _, y in xy.values())
    return {t: (x - ox, y - oy) for t, (x, y) in xy.items()}, ox, oy


def nibbles(span_bytes, rec):
    """canvas pixel values of one span: {canvas (x, y): index}."""
    xy, _, _ = cells(rec)
    out = {}
    for t, (x, y) in xy.items():
        for r in range(8):
            for c in range(8):
                b = span_bytes[t * TILE + r * 4 + (c >> 1)]
                out[(x + c, y + r)] = (b >> ((c & 1) * 4)) & 15
    return out


def test_matchlabel_rows_match_the_painter():
    rows = [r.rstrip("\n").split("\t") for r in open(TSV, encoding="utf-8")
            if r.strip() and not r.startswith("#")]
    assert len(rows) == len(RECORDS) + len(POSITIONS) == 69
    jp_rom = jp_rom_bytes()
    spans = []
    for k, (off, old, new) in enumerate(rows[:len(RECORDS)]):
        rec = RECORDS[k]
        pay, span, (x0, y0, x1, y1) = rec[1], rec[2], rec[4]
        assert int(off) == pay, "row %d offset drift" % k
        assert len(old) == len(new) == span * 2, "row %d not an in-place swap" % k
        spans.append((pay, pay + span))
        old_b, new_b = bytes.fromhex(old), bytes.fromhex(new)
        assert old_b == jp_rom[pay:pay + span], "row %d old bytes are not the JP ROM" % k
        assert new_b == block(jp_rom[:pay + span], rec), "row %d is not %r" % (k, rec[6])
        assert old != new, "row %d paints nothing" % k

        jp, en = nibbles(old_b, rec), nibbles(new_b, rec)
        box = {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
        cxy, _, _ = cells(rec)
        cw = max(x for x, _ in cxy.values()) + 8
        ch = max(y for _, y in cxy.values()) + 8
        ex0, ey0, ex1, ey1 = rec[8] if len(rec) > 8 else (0, 0, cw - 1, ch - 1)
        ebox = {(x, y) for x in range(ex0, ex1 + 1) for y in range(ey0, ey1 + 1)}
        assert ebox <= {(x, y) for x in range(cw) for y in range(ch)}, \
            "row %r writes English off its canvas" % rec[0]
        # a lone "-" is a minus value sign (komi -3.5), not a word split across lines
        assert not any(ln.endswith("-") and len(ln) > 1 for ln in rec[6]), \
            "row %r hyphen-splits a word" % rec[0]
        assert sum(1 for v in jp.values() if v), "row %d has no Japanese to erase" % k
        assert sum(1 for (x, y), v in jp.items() if v and (x, y) in box) > 40, \
            "row %r: the ink box misses the Japanese" % rec[0]
        assert not any(v and (x, y) not in ebox for (x, y), v in en.items()), \
            "row %r paints outside its English box" % rec[0]
        body_n, edge_n = rec[9] if len(rec) > 9 else (WHITE, OUTLINE)
        if "".join(rec[6]):  # a blanked sibling cell carries no ink at all
            assert any(v == body_n for v in en.values()), "row %r paints no body ink" % k
        assert not set(en.values()) - {FILL, body_n, edge_n}, \
            "row %r paints an index outside its body/edge pair" % k
        assert jp.keys() == en.keys() and all(
            p in box or jp[p] == en[p] or jp[p] == FILL for p in jp), \
            "row %r moved Japanese ink outside its ink box" % rec[0]
    spans.sort()
    for (a0, a1), (b0, b1) in zip(spans, spans[1:]):
        assert a1 <= b0, "rows %06X and %06X overlap" % (a0, b0)


def test_onoff_value_rows_match_the_begpage_twins_in_the_cap_family():
    """ruling 26 re-letters the menu/ring AUTO-SETUP value canvases - big ON 0x4EAFEC and small
    OFF 0x4EAEBC / 0x4EB2EC, byte-identical to the beginner page's big ON / small OFF - in the
    7/1 menu family (their AUTO / SETUP neighbours), not the 15/8 pad-title ink."""
    jp = jp_rom_bytes()
    assert jp[0x4EAFEC:0x4EB0EC] == jp[0x4F26EC:0x4F27EC], "big ON twin drifted from the page"
    base = jp[0x4EF7A4:0x4EF8A4]
    for off in (0x4EAEBC, 0x4EB2EC):
        assert jp[off:off + 0x100] == base, "small OFF twin %06X drifted from the page" % off
    tsv = {int(r[0]): r for r in (line.rstrip("\n").split("\t")
                                  for line in open(TSV, encoding="utf-8"))
           if r and r[0].strip() and not r[0].startswith("#")}
    for off in (0x4EAFEC, 0x4EAEBC, 0x4EB2EC):
        assert set(tsv[off][2]) <= set("017"), \
            "value canvas %06X used an index outside the 7/1 menu family" % off

def test_label_moves_land_on_a_real_cell_and_stay_on_screen():
    """position rows patch the (x, y) of a record this table knows, on-screen."""
    rows = [r.rstrip("\n").split("\t") for r in open(TSV, encoding="utf-8")
            if r.strip() and not r.startswith("#")]
    origins = {(x, y): (w, h) for rec in RECORDS for _, x, y, w, h in rec[3]}
    for (label, off, jp, en), (o, old, new) in zip(POSITIONS, rows[len(RECORDS):]):
        assert int(o) == off, "%s: row offset drift" % label
        assert old == struct.pack("<HH", *jp).hex(), "%s: JP xy drift" % label
        assert new == struct.pack("<HH", *en).hex(), "%s: not the patched xy" % label
        w, h = origins[jp]
        assert en[0] + 8 * w <= 240 and en[1] + 8 * h <= 160, "%s: moved off-screen" % label


def test_colour_plate_paints_both_siblings():
    """the 手番 plate cell (192,62) DMAs one of two sibling canvases; both must paint."""
    colour = [r for r in RECORDS if r[3] == [(0, 192, 62, 4, 8)]]
    assert [(r[0], r[1], r[4]) for r in colour] == [
        ("黒番", 0x4E729C, (2, 2, 30, 62)), ("白番", 0x4E769C, (2, 2, 30, 62))]


def test_ring_rows_paint_the_live_copy_only():
    """One canvas per ring pad cell, at the copy the fill probes proved live, in bank-2 ink;
    the sibling cells of a JP word that wraps two/three cells are blanked, and so are both
    byte-identical 定 copies of the handicap pad's title."""
    ring = [r for r in RECORDS if len(r) > 9 and r[9] == (15, 8)]
    assert [r[1] for r in ring] == [0x4EB50C, 0x4EB40C, 0x4EB72C, 0x4EB62C, 0x4EBE9C, 0x4EBD9C,
                                    0x4EC1C4, 0x4EC0C4, 0x4EBFC4, 0x4EC4EC, 0x4EC3EC, 0x4EC2EC,
                                    0x4F0964, 0x4F0864, 0x4EB8D4, 0x4EB854, 0x4EBAFC]
    assert all(r[9] == (15, 8) for r in ring), "ring rows must draw bank-2 body/edge nibbles"
    assert [r[6][0] for r in ring] == ["BOARD", "", "COLOR", "", "KOMI", "", "EFFECTS", "", "",
                                       "AUTO", "SETUP", "", "GAME", "SETUP", "HANDICAP", "", ""]
    jp = jp_rom_bytes()
    assert jp[0x4EB854:0x4EB8D4] == jp[0x4EBAFC:0x4EBB7C], "the 定 copies are not twins"
    cells = {(x, y) for r in RECORDS for _, x, y, _, _ in r[3]}
    assert {(112, 53), (129, 71), (147, 89), (179, 89)} <= cells, "pad entry cells missing"
    assert [r[6][0] for r in RECORDS if r[1] in (0x4EC60C, 0x4EC6F4, 0x4EC8BC, 0x4ECA84,
                                                 0x4ECC4C, 0x4ECE9C, 0x4ECE1C)] == \
        ["9", "13", "19", "BLACK", "WHITE", "NIGIRI", "NONE"]


def test_ring_centre_cells_are_the_painted_canvas():
    """The centre strip of the setup ring reads AUTO SETUP on the ring page and GAME SETUP on
    the beginner page. objmap.py --runs --rom-pool 0:0 on the scratch (work/gfx/p49/) resolves
    (87,64)+(119,64) at f021400 and (88,71)+(120,71) at f013400 to exactly these four runs, so
    no 0x200-wide record is missing and no live cell paints from unpainted art. The 設定 cell
    has one byte-identical twin (0x4EC3EC = 0x4F0864, both painted); the 対局 canvas has none."""
    centre = sorted((r[1], r[6][0]) for r in RECORDS
                    if r[1] in (0x4EC3EC, 0x4EC4EC, 0x4F0864, 0x4F0964))
    assert centre == [(0x4EC3EC, "SETUP"), (0x4EC4EC, "AUTO"),
                      (0x4F0864, "SETUP"), (0x4F0964, "GAME")]
    jp = jp_rom_bytes()
    assert jp[0x4EC3EC:0x4EC4EC] == jp[0x4F0864:0x4F0964], "the 設定 copies are not twins"
    assert jp.count(jp[0x4F0964:0x4F0A64]) == 1, "the 対局 canvas has an unpainted twin"


def test_short_words_are_blown_up():
    """the size digit in a 32x32 cell is drawn bigger than raw 5x7 capitals."""
    rec = next(r for r in RECORDS if r[6] == ("9",))
    pay, span = rec[1], rec[2]
    rom = bytearray(pay + span)
    for j in range(pay, pay + span):  # pretend Japanese ink, so the canvas decodes
        rom[j] = 0x11
    body = sum(1 for v in nibbles(block(rom, rec), rec).values() if v == WHITE)
    assert body > 2 * 5 * 7, "the 9 digit is not scaled up to fill its cell"


def test_handicap_chip_keeps_its_letter_gaps():
    """The 48x16 chip beside the stone (komi/hcap screens) carried HANDICAP at gap 0: the
    outline then fused the word into one black band (vision gate 2026-12-16, "crushed
    run"). 4 px caps fit 39 px, so every letter pair keeps a 1 px gap column, the word
    stays one <=7 px band, and nothing clips the chip edges."""
    jp = jp_rom_bytes()
    rec = next(r for r in RECORDS if r[1] == 0x4E9434)
    rows = [r.rstrip("\n").split("\t") for r in open(TSV, encoding="utf-8")
            if r.strip() and not r.startswith("#")]
    new = next(r[2] for r in rows if int(r[0]) == 0x4E9434)
    en = nibbles(bytes.fromhex(new), rec)
    ys = [y for y in range(16) if any(en.get((x, y)) == WHITE for x in range(48))]
    assert len(ys) <= 7, "HANDICAP is %d px tall: glyphs stretched" % len(ys)
    xs = [x for x in range(48) if any(en.get((x, y)) == WHITE for y in ys)]
    w = max(xs) - min(xs) + 1
    assert 36 <= w <= 44, "HANDICAP ink spans %d px" % w
    px0 = (48 - (8 * 5 - 1)) // 2  # 4 px caps, 1 px gaps, centred in the chip
    for i in range(7):
        g = px0 + (i + 1) * 5 - 1
        assert not any(en.get((g, y)) == WHITE for y in range(16)), \
            "letters %d-%d fused: gap column %d is white" % (i, i + 1, g)
    assert not any(en.get((x, y)) == WHITE for y in range(16) for x in (0, 47)), \
        "HANDICAP clips the chip edge"
