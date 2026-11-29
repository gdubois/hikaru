"""Every link-message record (pass 61: the LINK FAILED dialog and the CONNECTING... label; pass
63: setup, ready-to-start and the three saved-game confirms) must be exactly what
tools/gfx_atlas_text.py paints from the committed cell maps, the line recipes and the committed
roles shot - an edited map, a drifted old byte or a re-typed line all fail here (the pattern of
tests/test_gfx_link.py)."""
import os
import subprocess
import sys
import tempfile

import numpy as np
import pytest
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools", "shared", "tools"))
from atlas_codec import TILE, enc  # noqa: E402
from gfx_atlas_text import canvas, load_map, roles, tile_for  # noqa: E402

ROM = "build/Hikaru no Go (English).gba"
TSVS = ("patches/gfx_linkmsg.tsv", "patches/gfx_linksetup.tsv", "patches/gfx_linkstartable.tsv",
        "patches/gfx_linksaved1.tsv", "patches/gfx_linksaved2.tsv", "patches/gfx_linksaved3.tsv",
        "patches/gfx_linkconn.tsv", "patches/gfx_linkfriend.tsv")

BASE_FAIL = "docs/re/graphics/link_box_shipped.png"   # roles off the shipped STARTING LINK PLAY dialog
BASE_LABEL = "docs/re/graphics/link_label_forced.png"  # roles off the label record's own frame
BASE_SETUP = "docs/re/graphics/link_setup_forced.png"
BASE_READY = "docs/re/graphics/link_startable_forced.png"
BASE_SAVED1 = "docs/re/graphics/link_saved1_forced.png"
BASE_SAVED2 = "docs/re/graphics/link_saved2_forced.png"
BASE_SAVED3 = "docs/re/graphics/link_saved3_forced.png"
BASE_1P = "docs/re/graphics/link_1p_forced.png"
BASE_2P = "docs/re/graphics/link_2p_forced.png"
BASE_ENDED = "docs/re/graphics/link_ended_forced.png"
# the error record ships in the red palette 0x3252B0, whose halo nibble is not blue, so roles()
# cannot resolve ink/outline from its own frame - the base is the same frame shot with entry 7's
# palette pointer swapped to blue (work/gfx/p63a/poke7blue.tsv, docs/re/link-records-63a.md)
BASE_ERROR = "docs/re/graphics/link_error_blue_forced.png"
BASE_FRIEND = "docs/re/graphics/link_friend_forced.png"  # roles off the friend record's own frame
# (the label record's cells sit over different plate colours in the two frames, so the ink and
# outline indices resolve differently - the label pass needs its own base shot)

# (run base, committed tilecells map, roles base, [(top, x, text)]) - HG-04 payload tiles only,
# the record headers (0x3C4724, 0x3C4254, 0x3CA3C4, ...) are never written. Each record needs the
# shot of its own frame: the cells sit over different plate colours frame to frame, so ink and
# outline indices resolve differently (docs/re/multiplayer.md pass 61, link-records-63b.md).
PASSES = (
    (0x3C4734, "patches/gfx_linkfail_cells.txt", BASE_FAIL,
     [(48, 83, "LINK FAILED."),
      (64, 51, "CHECK THAT THE CABLE IS"),
      (80, 61, "CONNECTED CORRECTLY.")]),
    (0x3C4264, "patches/gfx_linkwait_cells.txt", BASE_LABEL,
     [(68, 86, "CONNECTING...")]),
    (0x3CA3D4, "patches/gfx_linksetup_cells.txt", BASE_SETUP,
     [(56, 78, "SETTING UP THE"),
      (70, 68, "GAME. PLEASE WAIT.")]),
    (0x3CB0A4, "patches/gfx_linkstartable_cells.txt", BASE_READY,
     [(68, 63, "GAME READY TO START.")]),  # x63: ink centre = the JP kanji's, rule 16 (pass 84)
    (0x3CB874, "patches/gfx_linksaved1_cells.txt", BASE_SAVED1,
     [(49, 51, "SAVED GAME DATA EXISTS."),
      (64, 67, "CHOOSING START OVER"),
      (80, 55, "ERASES THE SAVED DATA.")]),
    (0x3CCB84, "patches/gfx_linksaved2_cells.txt", BASE_SAVED2,
     [(49, 76, "SAVED GAME DATA"),
      (64, 54, "EXISTS BUT THE OPPONENT"),
      (80, 86, "IS DIFFERENT")]),
    (0x3CD8D4, "patches/gfx_linksaved3_cells.txt", BASE_SAVED3,
     [(49, 53, "IF YOU DELETE THE SAVED"),
      (64, 56, "GAME, IT WILL COUNT AS A"),
      (80, 64, "DRAW. ARE YOU SURE?")]),
    (0x3C66D4, "patches/gfx_link1p_cells.txt", BASE_1P,
     [(48, 70, "CONNECTED AS 1P."),
      (64, 50, "DO NOT UNPLUG THE CABLE"),
      (80, 58, "UNTIL THE LINK ENDS.")]),
    (0x3C77A4, "patches/gfx_link2p_cells.txt", BASE_2P,
     [(48, 70, "CONNECTED AS 2P."),
      (64, 50, "DO NOT UNPLUG THE CABLE"),
      (80, 58, "UNTIL THE LINK ENDS.")]),
    (0x3C88B4, "patches/gfx_linkended_cells.txt", BASE_ENDED,
     [(68, 87, "LINK ENDED.")]),
    (0x3C9084, "patches/gfx_linkerror_cells.txt", BASE_ERROR,
     [(48, 40, "COMMUNICATION ERROR OCCURRED"),
      (64, 50, "CHECK THAT THE CABLE IS"),
      (80, 59, "CONNECTED CORRECTLY.")]),
    (0x3C5A44, "patches/gfx_linkfriend_cells.txt", BASE_FRIEND,
     [(56, 63, "NOT REGISTERED AS A"),
      (70, 68, "FRIEND. REGISTER?")]),
)
PAYLOADS = ((0x3C4734, 0x3C4734 + 0x1300), (0x3C4264, 0x3C4264 + 0x4C0),
            (0x3CA3D4, 0x3CB094), (0x3CB0A4, 0x3CB864), (0x3CB874, 0x3CCB74),
            (0x3CCB84, 0x3CD8C4), (0x3CD8D4, 0x3CEC54),
            (0x3C66D4, 0x3C7794), (0x3C77A4, 0x3C88A4), (0x3C88B4, 0x3C9074),
            (0x3C9084, 0x3CA3C4), (0x3C5A44, 0x3C66C4))

for need in (ROM,) + tuple(p for _, _, p, _ in PASSES):
    if not os.path.exists(need):
        pytest.skip("%s not present (built image; reference shots are untracked inputs, "
                    "see docs/re/upstream.md)" % need, allow_module_level=True)


def _rows():
    rows = []
    for tsv in TSVS:
        for ln in open(tsv, encoding="utf-8"):
            if not ln.strip() or ln.startswith("#"):
                continue
            off, old, new = ln.rstrip("\n").split("\t")
            rows.append((int(off), bytes.fromhex(old), bytes.fromhex(new)))
    return rows


def test_rows_are_equal_length_replacements_inside_the_records():
    rows = _rows()
    assert len(rows) > 600, "%d rows is too few to cover seven dialogs" % len(rows)
    for off, old, new in rows:
        assert any(lo <= off and off + len(old) <= hi for lo, hi in PAYLOADS), \
            "row at %d is outside every record payload" % off
        assert len(old) == len(new), "row at %d changes ROM size" % off
        assert old != new, "row at %d paints nothing" % off


def test_stage_is_the_painters_output():
    """Undo the stage, re-paint both records from the committed inputs, demand this build."""
    rom = bytearray(open(ROM, "rb").read())
    cur = pre = bytearray(rom)
    for off, old, _ in _rows():
        pre[off:off + len(old)] = old
    cur = bytearray(pre)
    painted = 0
    for run, mapfile, baseimg, lines in PASSES:
        base = np.asarray(Image.open(baseimg).convert("RGB")).astype(int)
        core, shade = canvas(lines)
        for t, cells in sorted(load_map(mapfile, run)):
            ox, oy = max(cells, key=lambda c: core[c[1]:c[1] + 8, c[0]:c[0] + 8].sum())
            _, ink, outline = roles(cur, run, base, t, ox, oy)
            tile = enc(tile_for(core, shade, ink, outline, ox, oy))
            if cur[run + t * TILE:run + (t + 1) * TILE] != tile:
                painted += 1
            cur[run + t * TILE:run + (t + 1) * TILE] = tile
    assert cur == rom, "stage does not reproduce the shipped bytes"
    assert painted > 100, "the painter barely touched the records"


def test_the_copy_fits_measured_boxes():
    """Every line upper case and inside the live-cell box measured for its own record
    (docs/re/link-records.md, docs/re/link-records-63b.md)."""
    boxes = {0x3C4734: (32, 208, 40, 104), 0x3C4264: (80, 176, 56, 88),
             0x3CA3D4: (40, 200, 48, 96), 0x3CB0A4: (56, 184, 56, 88),
             0x3CB874: (32, 208, 40, 104), 0x3CCB84: (40, 200, 48, 96),
             0x3CD8D4: (32, 208, 40, 104), 0x3C66D4: (40, 200, 40, 104),
             0x3C77A4: (40, 200, 40, 104), 0x3C88B4: (56, 184, 56, 88),
             0x3C9084: (32, 208, 40, 104), 0x3C5A44: (40, 200, 48, 96)}
    for run, _mapfile, _base, lines in PASSES:
        lo, hi, ylo, yhi = boxes[run]
        for top, x, text in lines:
            assert text == text.upper()
            assert lo <= x and x + len(text) * 6 <= hi, "line %r leaves the box" % text
            assert ylo <= top and top + 7 <= yhi, "line %r leaves the box band" % text
    # Centring came from the JP ink extents; each record's English stays about as wide as the
    # kana it replaces (widest JP ink line per record, from the same measurements). The one
    # exception is the ready-to-start line, 1 px wider than its kana and still inside the box.
    jp_widest = {0x3C4734: 172, 0x3CA3D4: 146, 0x3CB0A4: 119, 0x3CB874: 160,
                 0x3CCB84: 148, 0x3CD8D4: 158, 0x3C66D4: 145, 0x3C77A4: 145,
                 0x3C88B4: 119, 0x3C9084: 172, 0x3C5A44: 146}
    for run, _mapfile, _base, lines in PASSES:
        if run not in jp_widest:
            continue
        widest = max(len(t) * 6 for _, _, t in lines)
        assert widest <= jp_widest[run] + 1, (run, widest, jp_widest[run])
    widths = [len(t) * 6 for _, _, t in PASSES[0][3]]
    assert widths == [72, 138, 120], widths


def test_the_rows_are_the_tools_output_on_the_reverted_image():
    """Run tools/gfx_atlas_text.py the way the stage was made - on the image the stage *starts
    from*, with the table's own lines - and demand its tiles equal the shipped bytes. Hand-shifted
    rows pass the painter test above and still ship the wrong plate: roles() reads the ink and
    outline indices out of the ROM it is handed, so painting over an already-lettered atlas
    resolves different colours (pass 84: 317 bytes of wrong nibbles at the odd start x)."""
    rom = open(ROM, "rb").read()
    with tempfile.TemporaryDirectory() as d:
        pre = os.path.join(d, "pre.gba")
        subprocess.run([sys.executable, "tools/gfx_stage_revert.py", ROM] +
                       [x for t in TSVS for x in ("--tsv", t)] +
                       ["--out", pre], check=True, capture_output=True)
        assert open(pre, "rb").read() != rom
        for run, mapfile, baseimg, lines in PASSES:
            out = os.path.join(d, "painted.gba")
            args = [sys.executable, "tools/gfx_atlas_text.py", pre, "--run", hex(run),
                    "--map", mapfile, "--base", baseimg, "--out", out]
            for top, x, text in lines:
                args += ["--line", "%d,%d:%s" % (top, x, text)]
            subprocess.run(args, check=True, capture_output=True)
            got = open(out, "rb").read()
            for t, _cells in sorted(load_map(mapfile, run)):
                lo, hi = run + t * TILE, run + (t + 1) * TILE
                assert got[lo:hi] == rom[lo:hi], \
                    "record 0x%X tile %d: the tool's byte at 0x%X is 0x%02X, the stage ships 0x%02X" \
                    % (run, t, lo, got[lo], rom[lo])
