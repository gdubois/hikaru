# Regression pin for work/gfx/p204/gfx_p204_settle_hook.tsv (pass-204 settle-crush
# hook, demoted out of patches/: a DO-NOT-WIRE artifact is not a wired stage).
# Pins the artifact shape: 4 site rows (manual ROM-convention BL encodings,
# NOT keystone output - keystone scrambles hw0 for these offsets and mGBA
# mis-branches) + 4 cave rows (40B, 16-bit-only instruction stream: no 32-bit
# branch halfwords), gate literal = dialog flag byte, exit/back literals
# matching the loop table, and cave ranges disjoint from every other
# patches/*.tsv claimed interval.
import os
import re
import struct
import glob

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TSV = os.path.join(ROOT, "work", "gfx", "p204", "gfx_p204_settle_hook.tsv")
ROM = os.path.join(ROOT, "work", "gfx", "p204", "base.gba")
FLAG = 0x02010010
SITES = [
    (0x0800515E, 0x08070938, 0x08005162, 0x0800519E),
    (0x08002E82, 0x08070964, 0x08002E86, 0x08002EDE),
    (0x08003798, 0x08070990, 0x0800379C, 0x08003802),
    (0x08004294, 0x080709BC, 0x08004298, 0x080042D6),
]
CAVE_MAX = 40


def _rows():
    out = []
    for line in open(TSV, encoding="utf8"):
        if line.startswith("#") or not line.strip():
            continue
        off, old, new = line.split()
        out.append((int(off), bytes.fromhex(old), bytes.fromhex(new)))
    return out


def _bl(src, dst):
    off = (dst - (src + 4)) >> 1
    return struct.pack("<HH", 0xF000 | ((off >> 11) & 0x3FF), 0xF800 | (off & 0x7FF))


@pytest.fixture(scope="module")
def rom():
    if not os.path.exists(ROM):
        pytest.skip("base scratch absent")
    return bytearray(open(ROM, "rb").read())


def test_row_count_and_order(rom):
    rows = _rows()
    assert len(rows) == 2 * len(SITES)
    for i, (head, cave, back, exit_) in enumerate(SITES):
        assert rows[2 * i][0] == head - 0x08000000
        assert rows[2 * i + 1][0] == cave - 0x08000000


def test_site_rows_are_manual_bl_and_match_rom(rom):
    rows = _rows()
    for i, (head, cave, _b, _e) in enumerate(SITES):
        off = head - 0x08000000
        _o, old, new = rows[2 * i]
        assert old == rom[off:off + 4]
        assert new == _bl(head, cave), "site encoding drifted from ROM convention"
        hw0, hw1 = struct.unpack("<HH", new)
        assert hw0 & 0xF800 == 0xF000 and hw1 & 0xF800 == 0xF800


def test_cave_rows_16bit_only_and_literals(rom):
    rows = _rows()
    for i, (_head, cave, back, exit_) in enumerate(SITES):
        off = cave - 0x08000000
        _o, old, new = rows[2 * i + 1]
        assert old == b"\x00" * CAVE_MAX and rom[off:off + CAVE_MAX] == old
        assert len(new) == CAVE_MAX
        code = new[:28]
        for hw in struct.unpack("<14H", code):
            op = hw >> 11
            assert op not in (0x1D, 0x1E, 0x1F), "32-bit branch in cave"
        assert struct.unpack("<III", new[28:40]) == (FLAG, exit_, back)
        # displaced halfwords re-emitted at cave+20 verbatim
        site_old = rows[2 * i][1]
        assert code[20:24] == site_old


def test_cave_ranges_disjoint_from_other_stages():
    taken = []
    for path in glob.glob(os.path.join(ROOT, "patches", "*.tsv")):
        if os.path.basename(path) == os.path.basename(TSV):
            continue
        for line in open(path, encoding="utf8"):
            if line.startswith("#") or not line.strip():
                continue
            m = re.match(r"(\d+)\t([0-9a-f]+)\t([0-9a-f]+)", line)
            if not m:
                continue
            off = int(m.group(1))
            taken.append((off, off + len(m.group(3)) // 2))
    for _head, cave, _back, _exit_ in SITES:
        lo, hi = cave - 0x08000000, cave - 0x08000000 + CAVE_MAX
        for tlo, thi in taken:
            assert hi <= tlo or lo >= thi, "cave overlaps %x-%x" % (tlo, thi)