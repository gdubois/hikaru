"""gfx_bandtext must refuse to stamp when the tile map misses ink cells.

A blank-but-mapped cell is the pass-117 failure class: the mask ink lands on a cell the
stamp never writes, the glyph renders with a hole, and nothing complains. The coverage
assert turns that into a loud exit before any byte is touched.
"""
import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANDTEXT = os.path.join(ROOT, "tools", "gfx_bandtext.py")
FONT = os.path.join(ROOT, "tools", "fonts", "DotGothic16-Regular.ttf")
pytestmark = pytest.mark.skipif(not os.path.exists(FONT), reason="untracked font input")


def run(tmp_path, rom, map_path, expect_fail):
    r = subprocess.run([sys.executable, "-X", "utf8", BANDTEXT, str(rom),
                        "--box", "0:0:16:16", "--text", "A", "--size", "16",
                        "--tiles-map", str(map_path)],
                       capture_output=True, text=True, cwd=ROOT)
    if expect_fail:
        assert r.returncode != 0, r.stdout + r.stderr
        assert "no cell for ink" in r.stderr
    else:
        assert r.returncode == 0, r.stderr


def test_partial_map_refuses_to_stamp(tmp_path):
    rom = tmp_path / "r.gba"
    rom.write_bytes(bytes(0x200))
    one = tmp_path / "map.tsv"
    one.write_text("0x100 0 0\n")  # covers rows 0-7 only; "A" ink runs past row 8
    run(tmp_path, rom, one, expect_fail=True)


def test_full_map_stamps(tmp_path):
    rom = tmp_path / "r.gba"
    rom.write_bytes(bytes(0x200))
    full = tmp_path / "map.tsv"
    full.write_text("".join("0x100 %d %d\n" % (x, y) for x in (0, 8) for y in (0, 8)))
    run(tmp_path, rom, full, expect_fail=False)