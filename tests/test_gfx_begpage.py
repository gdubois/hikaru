"""The beginner-page rows must stay in step with the painter."""
import os
import pytest
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
from gfx_begpage import FILL, OUTLINE, RECORDS, TILE, WHITE, block, tile_xy  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TSV = os.path.join(ROOT, "patches", "gfx_begpage.tsv")
JP_ROM = os.path.join(ROOT, "rom", "Hikaru no Go (Japan).gba")


def jp_rom_bytes():
    if not os.path.exists(JP_ROM):
        pytest.skip("rom/ not present (gitignored input; see README)")
    return open(JP_ROM, "rb").read()


def nibbles(span_bytes, rec):
    """canvas pixel values of one span: {canvas (x, y): index}."""
    xy = tile_xy(rec[3])
    ox = min(x for x, _ in xy.values())
    oy = min(y for _, y in xy.values())
    out = {}
    for t, (x, y) in xy.items():
        for r in range(8):
            for c in range(4):
                b = span_bytes[t * TILE + r * 4 + c]
                out[(x - ox + 2 * c, y - oy + r)] = b & 15
                out[(x - ox + 2 * c + 1, y - oy + r)] = b >> 4
    return out


def rows():
    return [r.rstrip("\n").split("\t") for r in open(TSV, encoding="utf-8")
            if r.strip() and not r.startswith("#")]


def test_begpage_rows_match_the_painter():
    table = rows()
    assert len(table) == len(RECORDS) == 17
    jp_rom = jp_rom_bytes()
    spans = []
    for k, (off, old, new) in enumerate(table):
        rec = RECORDS[k]
        pay, span = rec[1], rec[2]
        assert int(off) == pay, "row %d offset drift" % k
        assert len(old) == len(new) == span * 2, "row %d not an in-place swap" % k
        spans.append((pay, pay + span))
        old_b, new_b = bytes.fromhex(old), bytes.fromhex(new)
        assert old_b == jp_rom[pay:pay + span], "row %d old bytes are not the JP ROM" % k
        rom = bytearray(jp_rom[:pay + span])
        assert new_b == block(rom, rec), "row %d is not %r" % (k, rec[0])
        assert old != new, "row %d paints nothing" % k

        jp, en = nibbles(old_b, rec), nibbles(new_b, rec)
        assert jp.keys() == en.keys(), "row %r changed its canvas footprint" % rec[0]
        assert sum(1 for v in jp.values() if v) > 40, "row %r has no Japanese to erase" % rec[0]
        assert sum(1 for v in en.values() if v == WHITE) > 20, "row %r paints no body ink" % k
        # index-preserving: only the JP canvas's own ramp entries, and only 0/1/7 survive
        assert set(en.values()) <= set(jp.values()) | {FILL}, "row %r paints a new palette index" % rec[0]
        assert not set(en.values()) - {FILL, WHITE, OUTLINE}, \
            "row %r leaves Japanese strokes in the cell" % rec[0]
    spans.sort()
    for (a0, a1), (b0, b1) in zip(spans, spans[1:]):
        assert a1 <= b0, "rows %06X and %06X overlap" % (a0, b0)


def test_english_stays_in_its_canvas_and_on_screen():
    for rec in RECORDS:
        xy = tile_xy(rec[3])
        w = max(x for x, _ in xy.values()) - min(x for x, _ in xy.values()) + 8
        h = max(y for _, y in xy.values()) - min(y for _, y in xy.values()) + 8
        assert sum(tw * th for _, _, _, tw, th in rec[3]) * TILE == rec[2], \
            "%r: blocks do not fill the span" % rec[0]
        ex0, ey0, ex1, ey1 = rec[6] if len(rec) > 6 else (0, 0, w - 1, h - 1)
        assert 0 <= ex0 <= ex1 < w and 0 <= ey0 <= ey1 < h, "%r: English box off its canvas" % rec[0]
        for _, x, y, tw, th in rec[3]:
            assert 0 <= x and x + 8 * tw <= 240 and 0 <= y and y + 8 * th <= 160, \
                "%r: cell %s off-screen" % (rec[0], (x, y))
        # tile indices must tile the span exactly: a block whose start index collides with an
        # earlier one (or leaves holes) strands the JP bytes the tilemap still reads - the
        # ーマル record shipped that way (ノ at 16 over ーマル's 0..31) and the live cell showed
        # JP brush ink beside the English.
        n_tiles = rec[2] // TILE
        taken = []
        for start, _, _, tw, th in rec[3]:
            taken += list(range(start, start + tw * th))
        assert len(set(taken)) == len(taken), "%r: two blocks share a tile index" % rec[0]
        assert sorted(taken) == list(range(n_tiles)), \
            "%r: indices cover %d of %d tiles, holes strand JP ink" % (
                rec[0], len(set(taken)), n_tiles)


def test_undoyes_twin_is_written_at_both_offsets():
    """有 lives twice, byte-identical: the padstone table copy must carry the same art."""
    table = {int(r[0]): r for r in rows()}
    a, b = table[0x4EFBFC], table[0x7F18C8]
    assert len(a[1]) == len(b[1]) == 0x80 * 2, "the 有 copies are not both full 16x16 canvases"
    assert a[1] == b[1] and a[2] == b[2], "the 有 copies were painted differently"


def test_onoff_copies_are_byte_identical_in_the_jp_rom():
    """ruling 26 re-letters every byte-identical ON/OFF copy; the JP ROM keeps them equal, so
    the paint must too (the big ON twins 0x4F26EC/0x4EAFEC, the five small OFFs)."""
    jp = jp_rom_bytes()
    assert jp[0x4F26EC:0x4F27EC] == jp[0x4EAFEC:0x4EB0EC], "the big ON twins drifted"
    base = jp[0x4EF7A4:0x4EF8A4]
    for off in (0x4EAEBC, 0x4EB2EC, 0x4F2BEC, 0x7F0F68):
        assert jp[off:off + 0x100] == base, "small OFF copy %06X is not the JP twin" % off
    # the copies THIS stage writes (0x4F2BEC, padstone 0x7F0F68) must carry the same canvas as
    # the WARNING copy, and the body must be the cap family (body 7 / edge 1) at the full cell.
    table = {int(r[0]): r for r in rows()}
    for off in (0x4EF7A4, 0x4F2BEC, 0x7F0F68):
        assert set(table[off][2]) <= set("017"), \
            "small OFF copy %06X left a stroke outside the cap family" % off
    assert table[0x4EF7A4][2] == table[0x4F2BEC][2] == table[0x7F0F68][2], \
        "the small OFF copies this stage writes were painted differently"

def test_big_off_canvas_is_kept_as_jp():
    """The 64x32 beginner big OFF (0x4F1F8C+0x400) is JP's own serif Latin - already English
    lettering. Ruling 26 re-lettered it and ruling 35 capped that to scale 1, but the cap was
    twin collateral (the big ON / small OFF copies have byte-identical twins whose caps must
    match; this canvas has none - the ROM sweep finds the span exactly once) and scale 1 left
    48 ink bytes in the cell: the 2026-12-15 addendum flagged the near-blank canvas (JP 289)
    as a defect. kept-jp: no art stage row may write the span, and the JP art must stay a word.
    """
    jp = jp_rom_bytes()
    span = jp[0x4F1F8C:0x4F1F8C + 0x400]
    assert sum(1 for b in span if b) > 200, "the JP big OFF art is not there to keep"
    patches = os.path.join(ROOT, "patches")
    for name in sorted(os.listdir(patches)):
        if not (name.startswith("gfx_") and name.endswith(".tsv")):
            continue
        for r in open(os.path.join(patches, name), encoding="utf-8"):
            r = r.strip()
            if not r or r.startswith("#"):
                continue
            off, n = int(r.split("\t")[0]), len(r.split("\t")[1]) // 2
            assert not (off < 0x4F1F8C + 0x400 and off + n > 0x4F1F8C), \
                "%s row %06X re-letters the kept-jp big OFF" % (name, off)


def test_page_wording_matches_the_glossary():
    """the words the ring already uses must read the same here (glossary.md)."""
    words = {rec[0]: rec[4] for rec in RECORDS}
    assert words["対局"] == ("GAME",) and words["設定 (green)"] == ("SETUP",)
    assert words["初心"][0].startswith("BEGINNER") and words["設定"][0] == "SETUP"
    assert words["待"] == ("UNDO",) and words["無"] == ("NONE",)
    assert all("".join(rec[4]).strip() for rec in RECORDS), "a row paints no word"


def test_warning_reads_as_two_stacked_lines():
    """The WARNING chip (32x16 at (208,72)) must not be a stretched 3px sliver: the vision
    gate's 2026-12-16 crop read one-line 3px WARNING as crushed (12 px tall thin glyphs,
    N not tellable from H). The 4 px set stacks WARN/ING: two ink bands of <=7 px cap
    height, a gap row between them, 1 px letter gaps the outline can sit in, and no ink
    on the chip's edge columns."""
    jp = jp_rom_bytes()
    rec = next(r for r in RECORDS if r[1] == 0x4EF3A4)
    table = {int(r[0]): r for r in rows()}
    en = nibbles(bytes.fromhex(table[0x4EF3A4][2]), rec)
    ink_rows = [y for y in range(64)
                if any(en.get((x, y)) == WHITE for x in range(32))]
    runs = []
    for y in ink_rows:
        if runs and runs[-1][1] == y - 1:
            runs[-1][1] = y
        else:
            runs.append([y, y])
    assert len(runs) == 2, "WARNING is %d ink bands, not the stacked WARN/ING pair" % len(runs)
    for lo, hi in runs:
        assert hi - lo + 1 <= 7, "an ink band is %d px tall: glyphs stretched" % (hi - lo + 1)
        xs = [x for y in range(lo, hi + 1) for x in range(32) if en.get((x, y)) == WHITE]
        assert 12 <= max(xs) - min(xs) + 1 <= 32, "a WARNING line is the wrong width"
    assert runs[1][0] - runs[0][1] >= 1, "the two WARNING lines touch"
    for x in range(32):
        run = 0
        for y in range(64):
            run = run + 1 if en.get((x, y)) == WHITE else 0
            assert run <= 7, "a %d px vertical white sliver at x=%d: stretched glyphs" % (run, x)
    assert not any(en.get((x, y)) == WHITE for y in range(64) for x in (0, 31)), \
        "WARNING ink clips the chip edge"
