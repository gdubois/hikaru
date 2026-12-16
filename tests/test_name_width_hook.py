"""U2 gate for tools/build_name_width_hook.py (name-entry full-width -> half-width).

The hook stage replaces the grid handler's pair store at 0x0801AD72 with a bl to
a free-space cave that converts the custom full-width pair (lead 0x82 + ASCII
trail, e.g. 'B' -> 82 42) into a single half-width ASCII byte, so the dialog /
band / record name renders at the body text's narrow pitch instead of the
full-width wide pitch (docs/passes/open-bugs.md U2, build/name_render.ss0).

The plausible user-visible regressions these tests guard against: (a) the hook
not firing at all, leaving the wide-pitch name (the bug itself); (b) the cave
corrupting non-Latin pairs (real SJIS kana, the 81 40 empty-name filler), which
would garble every other buffer write through the site; (c) the cave losing the
handler's trailing movs r1,#0, desyncing the handler's state. They pin the
emitted site word and decode the emitted cave so any of the three cannot ship
silently.
"""
import os
import subprocess
import sys

import pytest
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILDER = os.path.join(ROOT, "tools", "build_name_width_hook.py")
TSV = os.path.join(ROOT, "work", "u2", "namewidth_hook.tsv")
BASE = os.path.join(ROOT, "rom", "Hikaru no Go (Japan).gba")

SITE = 0x0801AD72
SITE_OFF = SITE - 0x08000000
CAVE = 0x08070938
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)


@pytest.fixture(scope="module", autouse=True)
def _regen():
    """Regenerate the tsv from the committed builder (deterministic)."""
    r = subprocess.run([sys.executable, BUILDER], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout


def _rows():
    rows = []
    for line in open(TSV, encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        off, old, new = line.split("\t")
        rows.append((int(off), bytes.fromhex(old), bytes.fromhex(new)))
    return rows


def test_site_word_is_bl_to_cave_with_nop_pad():
    rows = _rows()
    assert len(rows) == 2
    off, old, new = rows[0]
    assert off == SITE_OFF
    base = open(BASE, "rb").read()
    assert base[off:off + len(old)] == old, "tsv old bytes no longer match base"
    insns = list(md.disasm(new[:4], SITE))
    assert len(insns) == 1 and insns[0].mnemonic == "bl"
    assert insns[0].op_str.lstrip("#") == f"{CAVE:#x}", "bl does not reach the cave"
    assert new[4:] == bytes.fromhex("c046"), "nop pad missing over moved movs"


def test_cave_converts_fw_latin_and_passes_other_pairs_through():
    rows = _rows()
    assert len(rows) == 2
    off, old, new = rows[0]
    cave_off, cave_old, blob = rows[1]
    assert cave_off == CAVE - 0x08000000
    base = open(BASE, "rb").read()
    assert base[cave_off:cave_off + len(cave_old)] == cave_old, \
        "cave region not zero on base"
    insns = list(md.disasm(bytes(blob), CAVE))
    seq = [(i.mnemonic, i.op_str.replace(" ", "").lower()) for i in insns]

    def has(m, *regs):
        return any(mn == m and all(r in o for r in regs) for mn, o in seq)

    # lead gate: extract the lead byte (mask the pair word's garbage high bits),
    # then compare it against 0x82
    assert has("lsls", "r3", "r1") and has("lsrs", "r3", "r3")
    assert any(mn == "cmp" and "#0x82" in o for mn, o in seq)
    # trail gate: printable ASCII range 0x20..0x7E via ands/cmp/bmi/bhi
    assert has("ands", "r3", "r1") and has("bmi") and has("bhi")
    assert any("#0x20" in o for mn, o in seq) and any("#0x7e" in o for mn, o in seq)
    # hit path: store the ASCII trail, then a zero byte (stride-2 slot kept clean)
    assert has("strb", "r3") and has("movs", "r3")
    # miss path: the site's original pair stores, then the handler's movs
    assert has("strb", "r0") and has("strb", "r1")
    assert ("pop", "{r3,pc}") in seq, "cave must restore r3 and return"


def test_fw_latin_predicate_table():
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    try:
        import build_name_width_hook as b
    finally:
        sys.path.pop(0)
    assert b.fw_latin_pair(0xFF8242) == 0x42          # 'B'
    assert b.fw_latin_pair(0xFF8220) == 0x20          # space at the low bound
    assert b.fw_latin_pair(0xFF827E) == 0x7E          # '~' at the high bound
    assert b.fw_latin_pair(0xFF821F) is None          # below the range
    assert b.fw_latin_pair(0xFF827F) is None          # above the range
    assert b.fw_latin_pair(0xFF8140) is None          # empty-name filler lead
    assert b.fw_latin_pair(0xFF935F) is None          # real SJIS kana lead
