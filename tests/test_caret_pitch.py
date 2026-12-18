"""caret_pitch.py contract (open bug U5): the gate must pass an 8 px-per-slot
caret advance and FAIL the 16 px engine pitch it was written to catch - a gate
that accepts the bug is worse than no gate. Synthetic 240x160 shots only; the
emulator side stays with mgba_run (repo convention: pytest = pure logic)."""
import os
import subprocess
import sys

import pytest
from PIL import Image

import _boot  # noqa: F401,E402  (puts tools/ on sys.path, repo convention)
from caret_pitch import band_rows, classify, runs  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOL = os.path.join(ROOT, "tools", "caret_pitch.py")
BG = (30, 30, 30)
BAND = (57, 16, 123)
WHITE = (255, 255, 255)
BRACKET = (150, 140, 210)


def make_shot(path, pitch, glyphs):
    """Name band y4-22; glyph k ink at x=89+8k (6 px wide); caret left edge at
    89 + pitch*(glyphs) + 1 with a 5 px bracket 8 px past it."""
    im = Image.new("RGB", (240, 160), BG)
    px = im.load()
    for y in range(4, 23):
        for x in range(240):
            px[x, y] = BAND
    for k in range(glyphs):
        for y in range(8, 21):
            for x in range(89 + 8 * k, 89 + 8 * k + 6):
                px[x, y] = WHITE
    left = 89 + pitch * glyphs + 1
    for y in range(8, 21):
        for x in range(left, left + 5):
            px[x, y] = BRACKET
        for x in range(left + 8, left + 13):
            px[x, y] = BRACKET
    im.save(path)


@pytest.fixture()
def shots(tmp_path):
    def build(pitch):
        paths = []
        for i in range(3):
            p = str(tmp_path / ("shot_f%06d.png" % (5000 + 100 * i)))
            make_shot(p, pitch, i + 1)
            paths.append(p)
        return paths
    return build


def run_tool(paths, *extra):
    return subprocess.run([sys.executable, TOOL, *paths, *extra],
                          capture_output=True, text=True)


def test_gate_passes_eight_px_advance(shots):
    r = run_tool(shots(8), "--expect", "8")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "caret pitches: [8, 8]" in r.stdout


def test_gate_fails_sixteen_px_advance(shots):
    r = run_tool(shots(16), "--expect", "8")
    assert r.returncode == 1
    assert "FAIL" in r.stdout and "[16, 16]" in r.stdout


def test_gate_without_expect_still_reports(shots):
    r = run_tool(shots(16))
    assert r.returncode == 0
    assert "caret pitches: [16, 16]" in r.stdout


def test_classify_splits_white_bracket_and_band():
    assert classify(WHITE) == "W"
    assert classify(BRACKET) == "C"
    assert classify(BAND) is None
    assert classify(BG) is None


def test_band_rows_and_runs_contract():
    im = Image.new("RGB", (240, 160), BG)
    px = im.load()
    for y in range(4, 23):
        for x in range(240):
            px[x, y] = BAND
    assert band_rows(px, 240, 160) == (4, 22)
    assert runs([0, 1, 2, 5, 6, 7, 20]) == [(0, 2), (5, 7)]