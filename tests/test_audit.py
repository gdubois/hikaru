"""Byte-level gate for the whole build: every change declared, no record overlaps, no
gfx run on a text string, all pointers decode. Skips without rom/ or a built ROM."""
import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_build_audit():
    if not os.path.exists(os.path.join(ROOT, "rom", "Hikaru no Go (Japan).gba")):
        pytest.skip("base ROM not present (rom/ is gitignored)")
    if not os.path.exists(os.path.join(ROOT, "build", "Hikaru no Go (English).gba")):
        pytest.skip("built ROM not present (run build.py)")
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "audit.py")],
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace", cwd=ROOT)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "findings: 0" in r.stdout, r.stdout


def test_idempotent_inplace_row_still_gated(tmp_path):
    """Token edits can make a row's en byte-identical to the v0.3 in-place copy, so
    insert() skips the row and its pointers stay on that in-place string. The audit's
    chain simulation must mirror that skip - but must still fail when one of those
    in-place copies is corrupted, or garbled dialogue ships past the gate."""
    built = os.path.join(ROOT, "build", "Hikaru no Go (English).gba")
    if not os.path.exists(os.path.join(ROOT, "rom", "Hikaru no Go (Japan).gba")):
        pytest.skip("base ROM not present (rom/ is gitignored)")
    if not os.path.exists(built):
        pytest.skip("built ROM not present (run build.py)")
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import audit
    rom = bytearray(open(built, "rb").read())
    victim = None
    for _tsv, _off, _max, en, ptrs, _ip in audit.text_rows():
        data = en.encode("cp932") + b"\0"
        for p in ptrs:
            tgt = int.from_bytes(rom[p:p + 4], "little") - 0x08000000
            if 0 <= tgt < 0x800000 and rom[tgt:tgt + len(data)] == data:
                victim = tgt
                break
        if victim is not None:
            break
    assert victim is not None, "no row points in place at its exact en string"
    rom[victim + 3] ^= 0xFF
    tmp = tmp_path / "corrupt.gba"
    tmp.write_bytes(bytes(rom))
    assert audit.main(built_path=str(tmp)) == 1, "corrupted in-place string passed the gate"


def test_stage_pools_mirror():
    """audit.stage_pools() regex-scrapes build.py's insert lines to mirror the --pool
    args. Pin the mirror: a reformat of build.py's command lines that the regex misses
    fails here instead of silently desyncing the audit's chain simulation."""
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import audit
    assert audit.stage_pools() == {"untranslated.tsv": 0, "script.tsv": 0x800000,
                                   "compliance.tsv": 0}
