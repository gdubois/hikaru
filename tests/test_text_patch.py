"""Identity test: base JP dump + committed text patch must reproduce the upstream
English v0.3 ROM byte-for-byte."""
import hashlib, os, subprocess, sys, tempfile

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

EN_SHA1 = "6fa52f27afcdaa9b8427d20be0a0661ce8fec931"


def test_text_patch_identity(tmp_path):
    rom = os.path.join(ROOT, "rom", "Hikaru no Go (Japan).gba")
    if not os.path.exists(rom):
        pytest.skip("rom/ not present (gitignored input; see README)")
    out = tmp_path / "en.gba"
    r = subprocess.run(
        [sys.executable, os.path.join(ROOT, "tools", "bps.py"), "apply", rom,
         os.path.join(ROOT, "patches", "hikago_v0.3_text.bps"), str(out)],
        capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert hashlib.sha1(out.read_bytes()).hexdigest() == EN_SHA1
