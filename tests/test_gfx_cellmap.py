"""gfx_cellmap coverage: the marker write must be invertible through a shot, and
the decoder must reject palette blocks whose colours cannot carry the marker."""
import os
import sys

from PIL import Image

TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools")
sys.path.insert(0, TOOLS)

import gfx_cellmap as CM  # noqa: E402
from gfx_bandtext import decode  # noqa: E402


def test_write_marks_each_block_uniquely(tmp_path):
    rom = tmp_path / "r.gba"
    rom.write_bytes(bytes(0x100))
    out = tmp_path / "m.gba"
    assert CM.main(["write", str(rom), "--out", str(out), "--from", "0x40", "--to", "0x80"]) == 0
    data = open(out, "rb").read()
    for b, off in enumerate((0x40, 0x60)):
        px = decode(data[off:off + 32], 2)
        assert px[0:8] == [(b & 15) + 1] * 8
        assert px[56:64] == [((b >> 4) & 15) + 1] * 8
        assert px[8:56] == [0] * 48


def _pal(blk_colors):
    raw = bytearray(16 * 32)
    for blk, five in blk_colors.items():
        for i in range(16):
            raw[blk * 32 + i * 2:blk * 32 + i * 2 + 2] = (five[i] | (five[i] << 5) | (five[i] << 10)).to_bytes(2, "little")
    return bytes(raw)


def test_read_decodes_cells_and_rejects_dead_blocks(tmp_path):
    five = list(range(16))  # distinct grey after pal_table expansion
    pal = _pal({0: five, 1: [7] * 16})
    cols = [((i << 3) | (i >> 2),) * 3 for i in range(16)]
    img = Image.new("RGB", (64, 16), (0, 0, 0))
    px = img.load()
    for sx, b in ((8, 3), (16, 4), (24, 200)):  # 200: outside the candidate run
        for c in range(8):
            px[sx + c, 0] = cols[(b & 15) + 1]
            px[sx + c, 7] = cols[((b >> 4) & 15) + 1]
    for c in range(8):  # an ink-looking cell: mixed top row must be rejected
        px[32 + c, 0] = cols[5 + (c % 2)]
        px[32 + c, 7] = cols[1]
        px[32 + c, 3] = (0, 0, 0)
    rows = CM.read_cells(img, CM.pal_table(pal, 0), 0x100, 0x200, (0, 0, 64, 16))
    assert rows == [(8, 0, 0x100 + 3 * 32), (16, 0, 0x100 + 4 * 32)]  # 200 falls outside hi
    blk, phase, n = CM.best_block(img, pal, 0x100, 0x200, (0, 0, 64, 16))
    assert (blk, phase, n) == (0, (0, 0), 2)  # block 1's single grey maps to idx 0 -> no marker cells


def test_read_finds_grid_off_by_one_from_band_origin(tmp_path):
    """The plate's cell grid need not align with the band origin (pass 119: the
    options record's rows start at y47 while the band said y48); the phase must be
    searched, not assumed from the band."""
    five = list(range(16))
    pal = _pal({0: five})
    cols = [((i << 3) | (i >> 2),) * 3 for i in range(16)]
    img = Image.new("RGB", (32, 24), (0, 0, 0))
    px = img.load()
    for sx, b in ((8, 3), (16, 4)):  # cell rows start at y3 and y11, band origin y0
        for c in range(8):
            px[sx + c, 3] = cols[(b & 15) + 1]
            px[sx + c, 10] = cols[((b >> 4) & 15) + 1]
            px[sx + c, 11] = cols[(b & 15) + 1]
            px[sx + c, 18] = cols[((b >> 4) & 15) + 1]
    rows = CM.read_cells(img, cols, 0x100, 0x200, (0, 0, 32, 24), phase=(0, 3))
    assert [(sx, sy, off) for sx, sy, off in rows] == [
        (8, 3, 0x100 + 3 * 32), (16, 3, 0x100 + 4 * 32),
        (8, 11, 0x100 + 3 * 32), (16, 11, 0x100 + 4 * 32)]
    blk, phase, n = CM.best_block(img, pal, 0x100, 0x200, (0, 0, 32, 24))
    assert (blk, n) == (0, 4) and phase[1] in (3, 4)


def test_full_pass_carries_one_index_per_block(tmp_path):
    rom = tmp_path / "r.gba"
    rom.write_bytes(bytes(0x100))
    out = tmp_path / "m.gba"
    assert CM.main(["write", str(rom), "--out", str(out), "--full", "1",
                    "--from", "0x40", "--to", "0x80"]) == 0
    data = open(out, "rb").read()
    assert decode(data[0x40:0x40 + 32], 2) == [1] * 64
    assert decode(data[0x60:0x60 + 32], 2) == [2] * 64
    five = list(range(16))
    pal = _pal({0: five})
    cols = [((i << 3) | (i >> 2),) * 3 for i in range(16)]
    img = Image.new("RGB", (32, 8), (0, 0, 0))
    px = img.load()
    for sx, i in ((8, 1), (16, 2)):
        for ry in range(8):
            for rx in range(8):
                px[sx + rx, ry] = cols[i]
    rows = CM.read_full(img, CM.pal_table(pal, 0), (0, 0, 32, 8))
    assert [(sx, i) for sx, _, i in rows if i] == [(8, 1), (16, 2)]
