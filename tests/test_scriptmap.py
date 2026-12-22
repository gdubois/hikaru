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
        exp = en.encode("cp932")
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


def test_sai_intro_block_fits_two_rows():
    """The Sai self-introduction block (0x2711bd-0x27133e) shipped three rows
    per line in EN while JP wrapped in two; the dialog box clipped the third
    row ('I was left...' lost its ending). Keep every line in the block at
    one break (<= 2 rows) and <= 60 chars so it fits the box."""
    block = set()
    with open(TSV, encoding="utf-8") as f:
        for ln in f:
            c = ln.split("\t")
            if len(c) >= 4 and 0x2711bd <= int(c[0], 16) <= 0x27133e:
                block.add(int(c[0], 16))
                assert c[3].count("↓") <= 1, c[0]
                assert len(c[3]) <= 56, (c[0], len(c[3]))  # two 28-char segments (dlgwrap)
    assert len(block) == 8, block


def test_unedited_script_insert_is_noop():
    import subprocess
    import sys
    out = "work/script_noop_check.gba"
    subprocess.run([sys.executable, "tools/text2.py", "insert", BUILD, TSV, out], check=True)
    assert open(out, "rb").read() == open(BUILD, "rb").read()

def test_max_column_matches_record_spacing():
    """extract() measures max_len from the record start to the first non-zero byte after
    it, so max_len can never exceed the distance to the next record (whose first byte is
    non-zero); it can be shorter when interleaved data sits in between. An inflated max
    (wave-2 refit, e.g. 0x272ded 65 -> 105) makes insert write in place past the slot and
    clobber the neighbouring record. Repair: tools/fix_tsv_max.py."""
    rows = []
    with open(TSV, encoding="utf-8") as f:
        for ln in f:
            if ln.startswith("#") or not ln.strip():
                continue
            c = ln.split("\t")
            rows.append((int(c[0], 16), int(c[1])))
    rows.sort()
    for (a, ma), (b, _mb) in zip(rows, rows[1:]):
        sp = b - a
        if 0 < sp <= 0x800:
            assert ma <= sp, f"row {a:#x} max_len {ma} > record spacing {sp}"
