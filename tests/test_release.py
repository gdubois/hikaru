"""release.py: the notes sha1 gate and the dry-run plan order."""
import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import release as REL  # noqa: E402


def test_notes_gate_requires_the_build_sha(tmp_path):
    n = tmp_path / "notes.md"
    n.write_text("release v9\n")
    assert not REL.notes_gate("abc123", str(n))
    n.write_text("release v9\nbuild sha1 abc123\n")
    assert REL.notes_gate("abc123", str(n))
    assert not REL.notes_gate("abc123", str(tmp_path / "missing.md"))


def test_dry_run_prints_the_gate_chain_in_order():
    r = subprocess.run(
        [sys.executable, "-X", "utf8",
         os.path.join(ROOT, "tools", "release.py"), "v9.9.9", "--dry-run"],
        capture_output=True, text=True)
    assert r.returncode == 0
    # release.py prints os.path.join commands: backslashes on Windows
    out = r.stdout.replace("\\", "/")
    for mark in ("tools/check.py", "tools/smoke.py", "bps.py make", "gh release"):
        assert mark in out, mark
    order = [out.index(m) for m in
             ("tools/check.py", "tools/smoke.py", "bps.py make", "gh release")]
    assert order == sorted(order)