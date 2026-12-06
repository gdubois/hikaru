"""gfx_preview.py: the repaint preview must agree with the font tables and the
Bresenham endpoints - the numbers a repainter trusts before any byte moves."""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools", "shared", "tools"))

import gfx_font as F  # noqa: E402
import gfx_preview as GP  # noqa: E402


def test_text_ink_is_the_glyph_ink_sum():
    word = "ERASE DATA"
    _, stats = GP.render(text=word, x=3, y=4)
    expect = sum(row.count("#") for ch in word for row in F.GLYPHS[ch])
    assert stats["text"]["ink"] == expect


def test_rule_endpoints_land_exactly():
    c, _ = GP.render(rules=["9,2,10"])
    assert c.px[9][2] and c.px[9][10]
    assert not c.px[9][1] and not c.px[9][11]
    assert not c.px[8][6] and not c.px[10][6]


def test_cli_reports_extent_and_writes_png(tmp_path):
    out = tmp_path / "p.png"
    r = subprocess.run([sys.executable, "-X", "utf8",
                        os.path.join(ROOT, "tools", "gfx_preview.py"),
                        "--text", "END", "--x", "1", "--y", "1",
                        "--rule", "9,1,5", "--out", str(out)],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert any(s.startswith("text 'END'") and "ink" in s for s in r.stdout.splitlines())
    assert out.exists() and out.stat().st_size > 0