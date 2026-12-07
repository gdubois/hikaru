"""Every text pointer entry named by text/script.tsv must decode as a u32
little-endian absolute 0x08xxxxxx pointer to a NUL-terminated string equal to
the expected column: the jp column on the base JP ROM, the en column on the
built ROM. Checks live in tools/tbl_validate.py; encoding proven in
docs/re/text-pointer.md."""
import os
import subprocess
import sys

import pytest

JP_ROM = "rom/Hikaru no Go (Japan).gba"
BUILD = "build/Hikaru no Go (English).gba"


def run(rom, expect):
    r = subprocess.run(
        [sys.executable, "-X", "utf8", "tools/tbl_validate.py", rom, "--expect", expect],
        capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    return r.stdout


def test_jp_rom_pointers_resolve_to_jp_column():
    if not os.path.exists(JP_ROM):
        pytest.skip("base ROM not present (needs gitignored rom/)")
    out = run(JP_ROM, "jp")
    assert "pointer entries resolve to the jp column" in out, out


def test_build_pointers_resolve_to_en_column():
    if not os.path.exists(BUILD):
        pytest.skip("built ROM not present (run build.py; needs gitignored rom/)")
    out = run(BUILD, "en")
    assert "pointer entries resolve to the en column" in out, out