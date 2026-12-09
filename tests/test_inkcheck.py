"""inkcheck coverage: the render-intent vs shipped-pixels diff must catch the
apex-class defect (ink present in the mask, absent in the shipped bitmap) and
nothing else. Synthetic bitmaps only - no emulator, no game ROM."""
import os
import sys

import pytest
from PIL import Image, ImageFont

TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools")
sys.path.insert(0, TOOLS)

import inkcheck  # noqa: E402
from gfx_labelbands import line_mask  # noqa: E402

FONT = os.path.join(TOOLS, "fonts", "DotGothic16-Regular.ttf")
needs_font = pytest.mark.skipif(not os.path.exists(FONT), reason="DotGothic16 not vendored")


@needs_font
def mask_of(text, bold=False):
    return line_mask(text, ImageFont.truetype(FONT, 16), 2, bold=bold)


@needs_font
def test_bold_keeps_the_apex():
    thin, bold = mask_of("A"), mask_of("A", bold=True)
    top = lambda m: sum(1 for i in range(m.width) if m.load()[i, 0] > 110)
    assert top(thin) >= 1
    assert top(bold) == top(thin) + 1  # fake bold ORs the 1 px apex with its empty right


def ink_set(m, at):
    return {(at[0] + i, at[1] + j) for j in range(m.height) for i in range(m.width)
            if m.load()[i, j] > 110}


@needs_font
def test_exact_shipment_has_no_defect():
    m = inkcheck.expected_mask("ERASE DATA", FONT, 16, 2, True)
    dx, dy, miss, extra = inkcheck.diff(m, ink_set(m, (65, 53)), (65, 53))
    assert (dx, dy) == (0, 0) and miss == [] and extra == []


@needs_font
def test_missing_top_row_is_the_defect():
    m = inkcheck.expected_mask("ERASE DATA", FONT, 16, 2, True)
    shipped = ink_set(m, (65, 53))
    apex = {p for p in shipped if p[1] == 53}  # the A-top row: what the atlas gap ate
    dx, dy, miss, _ = inkcheck.diff(m, shipped - apex, (65, 53))
    assert set(miss) == apex and (dx, dy) == (0, 0)


@needs_font
def test_search_finds_the_placement_and_extra_ink():
    m = inkcheck.expected_mask("END", FONT, 16, 2, True)
    shipped = ink_set(m, (13, 18))  # placed 3 right, 2 up of --at
    stray = (13 + m.width + 1, 18)  # inside bbox+2, not owned by the word
    shipped.add(stray)
    dx, dy, miss, extra = inkcheck.diff(m, shipped, (10, 20))
    assert (dx, dy) == (3, -2) and miss == [] and extra == [stray]


def test_ink_readers(tmp_path):
    img = Image.new("RGB", (16, 8), (240, 240, 240))
    for x, y in [(2, 2), (3, 2), (4, 3)]:
        img.putpixel((x, y), (20, 20, 20))
    assert inkcheck.ink_from_shot(img, (0, 0, 16, 8), "dark") == {(2, 2), (3, 2), (4, 3)}
    img.putpixel((5, 5), (252, 252, 88))
    assert inkcheck.ink_from_shot(img, (0, 0, 16, 8), "color:252,252,88") == {(5, 5)}
    p = tmp_path / "s.png"
    img.save(p)
    assert inkcheck.ink_from_shot(Image.open(p), (0, 0, 16, 8), "dark") == {(2, 2), (3, 2), (4, 3)}
    # ROM mode: one 4bpp tile whose pixels spell the ink set, mapped at (0, 0)
    tile = bytearray(32)
    for x, y in [(2, 2), (3, 2)]:
        tile[y * 4 + x // 2] |= 1 << (0 if x % 2 == 0 else 4)
    rom = bytearray(64)
    rom[8:40] = tile
    assert inkcheck.ink_from_rom(bytes(rom), [(8, 0, 0)], (0, 0, 8, 8), {1}) == {(2, 2), (3, 2)}


@needs_font
def test_cli_gates(tmp_path):
    m = inkcheck.expected_mask("END", FONT, 16, 2, True)
    at = (4, 4)
    img = Image.new("RGB", (64, 32), (240, 240, 240))
    for x, y in ink_set(m, at):
        img.putpixel((x, y), (20, 20, 20))
    p = tmp_path / "shot.png"
    img.save(p)
    args = ["--shot", str(p), "--box", "0:0:64:32", "--at", "4:4", "--text", "END"]
    assert inkcheck.main(list(args)) == 0
    for x, y in ink_set(m, at):  # eat the top two rows: the apex class
        if y < at[1] + 2:
            img.putpixel((x, y), (240, 240, 240))
    img.save(p)
    assert inkcheck.main(list(args)) == 1
    # colour gate: yellow present -> 0, absent -> 1
    img.putpixel((4, 4), (252, 252, 88))
    img.save(p)
    assert inkcheck.main(["--shot", str(p), "--box", "0:0:8:8", "--expect-color",
                          "252,252,88"]) == 0
    img.putpixel((4, 4), (240, 240, 240))
    img.save(p)
    assert inkcheck.main(["--shot", str(p), "--box", "0:0:8:8", "--expect-color",
                          "252,252,88"]) == 1
