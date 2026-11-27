"""Gate: no JP name order and no glossary-Avoid spellings ship (decisions.md 33).
The v0.3 half of the scan needs the gitignored docs/re/hikago/hikago.xml."""
import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_compliance_clean():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "compliance.py")],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    if not os.path.exists(os.path.join(ROOT, "docs", "re", "hikago", "hikago.xml")):
        assert "corpus skip" in r.stdout
