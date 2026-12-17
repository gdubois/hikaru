"""gfx_glyphs owns the painter family's glyph mechanics, so its tests pin the
traps that bit this family before: nibble order, the planar-vs-chunky swap
(pass 35), pitch/fit arithmetic, and the byte-identity of the three painters
migrated onto it (C4, 2026-12-17)."""
import os
import subprocess
import sys
from collections import Counter

import pytest

import _boot  # noqa: F401
import gfx_glyphs as GG  # noqa: E402
from gfx_font import GLYPHS, face_for  # noqa: E402
from gfx_barwords import STRIDE, TILE_OF, WORD0  # noqa: E402
from gfx_bubbles import RECORDS as BUBBLES  # noqa: E402
from gfx_matchlabels import RECORDS as LABELS  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JP_ROM = os.path.join(ROOT, "rom", "Hikaru no Go (Japan).gba")


def jp_rom_bytes():
    """The base JP ROM the stages are cut against (gitignored input)."""
    if not os.path.exists(JP_ROM):
        pytest.skip("rom/ not present (gitignored input; see README)")
    with open(JP_ROM, "rb") as f:
        return f.read()


def test_chunky_nibble_order_is_low_left():
    """The family's OBJ strips put the LEFT pixel in the low nibble
    (docs/skill-gotchas.md, pass 35): flip it and every pixel pair swaps
    on screen."""
    xy = GG.tile_xy([(0, 0, 0, 1, 1)])
    cv = [[0] * 8 for _ in range(8)]
    cv[0][0] = 7
    out = bytearray(GG.TILE)
    GG.encode_strip(out, cv, xy, 0, 0)
    assert out[0] == 0x07, "the left pixel is not in the low nibble"
    cv[0][0] = 0
    cv[0][1] = 7
    out = bytearray(GG.TILE)
    GG.encode_strip(out, cv, xy, 0, 0)
    assert out[0] == 0x70, "the right pixel is not in the high nibble"
    cv, _, _ = GG.decode_strip(bytes([0x37] + [0] * 31), xy)
    assert cv[0][0] == 7 and cv[0][1] == 3, "decode does not agree with encode"


def test_planar_and_chunky_are_not_interchangeable():
    """pass-35 dash trap: the same pixels written with GBA's planar layout and
    read back as this family's chunky strips render as garbage - the two 4bpp
    layouts each round-trip only through their own fmt."""
    px = [0] * 64
    px[0] = 1  # row 0, leftmost pixel
    px[9] = 2  # row 1, leftmost pixel
    chunky = GG.tile_bytes(px, "chunky")
    planar = GG.tile_bytes(px, "gba")
    assert chunky != planar, "the two layouts produced the same bytes"
    assert GG.tile_nibbles(chunky, "chunky") == px
    assert GG.tile_nibbles(planar, "gba") == px
    assert GG.tile_nibbles(planar, "chunky") != px, "a planar tile read as chunky survived"


def test_real_strips_round_trip_through_the_codec():
    """decode_strip -> encode_strip reproduces the JP ROM's own baked strips
    (bar words, bubbles, match labels): real kanji art is not nibble-symmetric,
    so a flipped order or a planar/chunky swap cannot survive - and every tile
    of every span is covered, or a painter would leave JP art unpainted.

    Byte identity is asserted per uniquely-claimed tile: the B53 投了します
    strip's measured blocks genuinely overlap (five coords claimed by two
    tiles each), and there the painter's own output replaces the losing
    tile's art - by design, not by codec drift. Canvas-level stability
    (decode/encode/decode) covers every strip, overlaps included."""
    rom = jp_rom_bytes()
    strips = [(WORD0 + STRIDE * k, STRIDE, TILE_OF) for k in range(6)]
    strips += [(rec[1], rec[2], GG.tile_xy(rec[3])) for rec in BUBBLES]
    strips += [(rec[1], rec[2], GG.tile_xy(rec[3])) for rec in LABELS]
    for off, size, xy in strips:
        assert len(xy) * GG.TILE == size, "span %06X: tiles do not cover the strip" % off
        span = rom[off:off + size]
        cv, ox, oy = GG.decode_strip(span, xy)
        out = bytearray(size)
        GG.encode_strip(out, cv, xy, ox, oy)
        back, _, _ = GG.decode_strip(bytes(out), xy)
        assert back == cv, "strip %06X: decode/encode/decode is not stable" % off
        claimed = Counter(xy.values())
        for t in xy:
            if claimed[xy[t]] != 1:
                continue  # overlapping blocks: the loser's art is replaced, by design
            j = t * GG.TILE
            assert bytes(out[j:j + GG.TILE]) == span[j:j + GG.TILE], \
                "strip %06X tile %d did not round-trip" % (off, t)


def test_text_round_trips_through_strip_bytes():
    """The full painter pipeline - decode, draw, encode, decode - over real ROM
    bytes as the untouched backdrop: drawn pixels come back where they went in,
    and nothing else moves."""
    rom = jp_rom_bytes()
    rec = BUBBLES[0]  # the 1回 パスします bubble's own JP strip
    span = rom[rec[1]:rec[1] + rec[2]]
    xy = GG.tile_xy(rec[3])
    cv, ox, oy = GG.decode_strip(span, xy)
    base = [row[:] for row in cv]
    painted = GG.draw(cv, "GO", 0, 0, GLYPHS, 7)
    assert painted
    out = bytearray(len(span))
    GG.encode_strip(out, cv, xy, ox, oy)
    back, _, _ = GG.decode_strip(bytes(out), xy)
    for x, y in painted:
        assert back[y][x] == 7, \
            "pixel (%d, %d) did not survive the strip round trip" % (x, y)
    for y in range(len(base)):
        for x in range(len(base[0])):
            if (x, y) not in painted:
                assert back[y][x] == base[y][x], \
                    "pixel (%d, %d) drifted off the backdrop" % (x, y)


def test_pitch_and_fit_arithmetic():
    """The pitch/fit numbers the painters used to re-derive inline."""
    glyphs4, _ = face_for(4)
    assert GG.text_width(GLYPHS, "PASS") == 23  # 4 letters, 5 px + 1 px gap
    assert GG.text_width(glyphs4, "HANDICAP") == 39  # 8 letters, 4 px + 1 px gap
    assert GG.fit(("HANDICAP",), 48, 16, glyphs4) == (1, 1, 1)  # the 48x16 chip
    assert GG.fit(("KO", "MI"), 16, 32, face_for(3)[0]) == (1, 1, 2)  # 3 px set stretches taller
    assert GG.fit(("BEGINNER SETTINGS",), 16, 16, GLYPHS) is None  # nothing fits 16x16


def test_edge_index_drops_the_edge_on_the_3px_face():
    """pass 87: the 3 px set's letters sit 1 px apart, so its dark edge would
    fuse the word - edge_index hands back the fill instead; wider faces keep it."""
    assert GG.edge_index(1, 3, 0) == 0
    assert GG.edge_index(1, 5, 0) == 1
    assert GG.edge_index(8, 4, 0) == 8


def test_draw_scales_every_stroke():
    """Each '#' becomes a scale x sy block: scale 2 quadruples the ink, sy 2
    doubles it - the painters used to re-derive both loops."""
    hashes = sum(row.count("#") for ch in "AB" for row in GLYPHS[ch])
    cv = [[0] * 40 for _ in range(40)]
    GG.draw(cv, "AB", 0, 0, GLYPHS, 7, scale=2)
    assert sum(1 for row in cv for v in row if v == 7) == 4 * hashes
    cv = [[0] * 40 for _ in range(40)]
    GG.draw(cv, "AB", 0, 0, GLYPHS, 7, sy=2)
    assert sum(1 for row in cv for v in row if v == 7) == 2 * hashes


def test_draw_exits_on_a_missing_glyph():
    """A painter shipping a word with a character outside the table must fail
    loudly, with the family's message - not paint a hole."""
    table = {ch: rows for ch, rows in GLYPHS.items() if ch != "Q"}
    with pytest.raises(SystemExit, match="no glyph 'Q' in gfx_font"):
        GG.draw([[0] * 8 for _ in range(8)], "AQ", 0, 0, table, 7)


@pytest.mark.parametrize("name", ("gfx_barwords", "gfx_bubbles", "gfx_matchlabels"))
def test_migrated_painter_reproduces_the_shipped_stage(name, tmp_path):
    """C4 migration proof: regenerating each painter's stage from the base JP
    ROM reproduces the checked-in patches/ bytes exactly - the migration is
    byte-preserving on shipped output."""
    jp_rom_bytes()  # skip gate
    out = tmp_path / (name + ".tsv")
    subprocess.run([sys.executable, "-X", "utf8",
                    os.path.join("tools", name + ".py"), JP_ROM, "--tsv", str(out)],
                   cwd=ROOT, check=True)
    with open(os.path.join(ROOT, "patches", name + ".tsv"), encoding="utf-8") as f:
        shipped = f.read()
    with open(out, encoding="utf-8") as f:
        regenerated = f.read()
    assert regenerated == shipped, \
        "%s regeneration drifted from the shipped stage" % name