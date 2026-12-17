"""Pass-195 warn-banner seams: candidate applier, ink scanner, entry-index pin.

Locks the bytes behind the name_warn banner colour fix (ink nibble 9 -> 15 in
gfx_marquee chunks 8-12) so a re-regression or a stale candidate TSV fails here
instead of on screen. The candidate TSV lives in work/ (uncommitted), so its
rows skip when absent; the JP-base ramp pin and the synthetic tool gates always
run.
"""
import importlib.util
from collections import Counter
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
import _boot  # noqa: F401,E402
import banner_colour_apply as bca  # noqa: E402
import banner_ink_scan as bis  # noqa: E402

JP_ROM = ROOT / "rom" / "Hikaru no Go (Japan).gba"
CANDIDATE = ROOT / "work" / "gfx" / "p195" / "candidate_banner_colour.tsv"
# gfx_marquee chunks 8-12: the warn-banner glyph tiles (8x8 4bpp, 5x7 caps).
BANNER_CHUNKS = (0x4FDEAC, 0x4FDFAC, 0x4FE0AC, 0x4FE1AC, 0x4FE2AC)


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_applier_writes_verified_rows_only(tmp_path):
    rom = bytearray(4096)
    rom[16:18] = b"\x90\x09"
    src = tmp_path / "in.gba"
    src.write_bytes(bytes(rom))
    tsv = tmp_path / "cand.tsv"
    tsv.write_text(f"16\t9009\t0f00\n", encoding="utf-8")
    dst = tmp_path / "out.gba"
    bca.apply_tsv(str(tsv), str(src), str(dst))
    assert dst.read_bytes()[16:18] == b"\x0f\x00"
    tsv.write_text("16\taa00\t0f00\n", encoding="utf-8")
    try:
        bca.apply_tsv(str(tsv), str(src), str(dst))
    except ValueError:
        pass
    else:
        raise AssertionError("stale old_hex must not write")


def test_ink_scan_groups_columns(tmp_path):
    img = Image.new("RGB", (40, 12), (0, 0, 0))
    for x in (5, 6, 7, 8, 9, 15, 16, 17, 18, 19):
        for y in range(12):
            img.putpixel((x, y), (200, 100, 0))
    p = tmp_path / "shot.png"
    img.save(p)
    rule = lambda q: q[0] > 128  # noqa: E731
    runs = bis.ink_runs(str(p), 0, 12, rule)
    assert runs == [(5, 9), (15, 19)]
    assert bis.gaps(runs) == [5]


def test_jp_banner_body_entry_is_15():
    """JP marquee chunks 8-12 ramp 9..15 with body nibble 15 (dominant) and
    highlight 9: 15 is the entry the EN redraw must point its ink at."""
    if not JP_ROM.exists():
        import pytest
        pytest.skip("JP base rom absent")
    rom = JP_ROM.read_bytes()
    for off in BANNER_CHUNKS:
        c = Counter()
        for b in rom[off:off + 256]:
            c[b & 15] += 1
            c[b >> 4] += 1
        nonzero = {k: v for k, v in c.items() if k}
        assert max(nonzero, key=nonzero.get) == 15, hex(off)
        assert nonzero.get(9), hex(off)


def test_candidate_tsv_is_the_entry_swap():
    if not CANDIDATE.exists():
        import pytest
        pytest.skip("candidate TSV not staged")
    rows = bca.parse_tsv(str(CANDIDATE))
    assert [off for off, _, _ in rows] == list(BANNER_CHUNKS)
    for off, old, new in rows:
        on = {int(ch, 16) for ch in old}
        nn = {int(ch, 16) for ch in new}
        assert on <= {0, 9}, hex(off)
        assert nn == {0, 15}, hex(off)
        assert len(old) == len(new) == 512