"""text/script.tsv must stay in sync with the build: every row's en lives where its
pointer slots say (in place, or in the free zone for overflow rows text2 repointed),
and the EN bytes there equal the `en` column. Regenerate with
`python3 -X utf8 tools/scriptmap.py` if this fails."""
import os
import re
import struct

import pytest

BUILD = "build/Hikaru no Go (English).gba"
TSV = "text/script.tsv"


if not os.path.exists(BUILD):
    pytest.skip("built ROM not present (run build.py; needs gitignored rom/)", allow_module_level=True)


def test_script_tsv_offsets_match_build():
    rom = open(BUILD, "rb").read()
    with open(TSV, encoding="utf-8") as f:
        rows = [ln.rstrip("\n").split("\t") for ln in f if ln.strip()]
    assert len(rows) > 3000
    for off, maxlen, jp, en, ptrs in rows:
        bo = int(off, 16)
        exp = en.encode("shift_jis")
        tgt = bo
        got = rom[bo:bo + len(exp) + 1].split(b"\0")[0]
        if got != exp:
            # overflow row: text2 repointed it into the free zone; the slots hold the
            # repoint target, so follow the first pointer instead
            assert ptrs.split(), off
            tgt = struct.unpack_from("<I", rom, int(ptrs.split()[0], 16))[0] - 0x08000000
            got = rom[tgt:tgt + len(exp) + 1].split(b"\0")[0]
        assert got == exp, off
        for p in ptrs.split():
            val = struct.unpack_from("<I", rom, int(p, 16))[0]
            assert val - 0x08000000 == tgt, (p, hex(val))


def test_unedited_script_insert_is_noop():
    import subprocess
    import sys
    out = "work/script_noop_check.gba"
    subprocess.run([sys.executable, "tools/text2.py", "insert", BUILD, TSV, out], check=True)
    assert open(out, "rb").read() == open(BUILD, "rb").read()
