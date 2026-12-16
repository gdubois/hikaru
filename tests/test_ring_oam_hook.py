"""pass-179 gate for work/gfx/p179/build_ring_oam_hook.py (the setup-slot OAM gate).

The pass-168s pitch-10 cave stages OAM x/y for every screen; on the setup ring /
multiplayer / link screens its staging words are corrupted (w1 sets measured in
work/gfx/p179/dumps2/) and the pitch-10 ladder crushes labels - the garble class the
2026-12-16 vision battery flagged on match_setup / komi_values / hcap_values /
match_tabs / freeplay / multiplayer. The gate trampoline at 0x08072700 restores the
cave call site's two original stores (str r0,[r4] and str r1,[r4,#0x20], same pair the
pass-180 skip path performs) on those w1 sets; on a miss it restores r0-r3 and chains
to the RSG trampoline at 0x08072790 (beg pin + fp gate + cave, moved off 0x08072674).

Plausible user-visible regressions these tests guard against, all of which would ship
silently as on-screen garble:
  * dropping the scene != 4 guard -> the beginner page loses its X pin (pass-174);
  * a gate range overlapping the pass-180 skip ranges (0xEC0-0xED4, 0x8010-0x8024) or
    the name-entry band -> a clean screen turns garbled (double handling);
  * a hit path that stores live r0/r1 instead of the pushed copies -> the cave's own
    register use clobbers the positions and the slot crushes differently;
  * a miss bl that no longer chains to 0x08072790 -> the sibling's beg pin / freeplay
    gate die (Main arbitration 2026-12-16 moved the sibling entry off 0x08072674).
The bytes are pinned off patches/ring_oam_hook.tsv, decoded with capstone Thumb.
"""
import os
import sys

import pytest
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TSV = os.path.join(ROOT, "patches", "ring_oam_hook.tsv")

HOOK = 0x08072700
SIBLING = 0x08072674          # beg row1's new bl target: the site's old-bytes word
MISS = 0x08072790             # RSG trampoline entry: the gate's miss chain target
SITE = 0x08005E18
SCENE = 0x02007D5E

# ranges the gate must NOT touch: pass-180 skip (panel rows / tab row) and the
# name-entry staging band the cave is legitimate for (pass-168s/169).
FOREIGN = (
    (0xEC0, 0x15), (0x8010, 0x15),
    (0x2C0, 0x1D), (0x738, 0xA1), (0xB40, 0x10), (0x500, 0x10), (0x600, 0x10),
)


def rows():
    out = []
    for line in open(TSV):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        off, old, new = line.split("\t")[:3]
        out.append((int(off), bytes.fromhex(old), bytes.fromhex(new)))
    return out


@pytest.fixture(scope="module")
def blob():
    rs = rows()
    assert len(rs) == 2, "expected hook blob + site re-chain rows"
    assert rs[0][0] == HOOK - 0x08000000
    assert set(rs[0][1]) == {0}, "hook region must start as a zero run"
    return rs[0][2]


def disasm(blob):
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    return list(md.disasm(blob[:len(blob) - 36], HOOK))  # last 36 bytes = range table


def miss_addr(insns):
    for i in insns:
        if i.mnemonic == "bl":
            return i.address
    pytest.fail("no bl in the gate blob")


def test_scene_guard_pins_beginner_page(blob):
    insns = disasm(blob)
    idx = None
    for n, i in enumerate(insns):
        if i.mnemonic == "movw" and i.op_str.endswith("#0x7d5e"):
            idx = n
    assert idx is not None, "scene halfword 0x7d5e never loaded"
    assert insns[idx + 1].mnemonic == "movt"
    seq = [i.mnemonic for i in insns[idx:idx + 4]]
    assert seq == ["movw", "movt", "ldrh", "cmp"], seq
    assert insns[idx + 3].op_str.endswith("#4"), "scene compare must be == 4"
    assert insns[idx + 4].mnemonic == "beq", "scene 4 must branch to the miss chain"
    tgt = int(insns[idx + 4].op_str.lstrip("#"), 16)
    assert tgt == miss_addr(insns) - 8, "scene hit must chain to the sibling, not the cave"


def test_ranges_disjoint_from_foreign_staging(blob):
    tbl = blob[-36:]
    pairs = [(int.from_bytes(tbl[k:k + 2], "little"),
              int.from_bytes(tbl[k + 2:k + 4], "little")) for k in range(0, 36, 4)]
    for lo, span in pairs:
        for flo, fspan in FOREIGN:
            overlap = lo < flo + fspan and flo < lo + span
            assert not overlap, "gate range %04x+%02x overlaps foreign %04x+%02x" % (
                lo, span, flo, fspan)


def test_hit_path_stores_the_pushed_copies(blob):
    insns = disasm(blob)
    hit = None
    for n, i in enumerate(insns):
        if i.mnemonic == "str" and i.op_str == "r0, [r4]":
            hit = n
    assert hit is not None, "hit path must store r0 to [r4]"
    assert insns[hit - 2].op_str == "r0, [sp]", "r0 must come from the pushed copy"
    assert insns[hit - 1].op_str == "r1, [sp, #4]", "r1 must come from the pushed copy"
    assert insns[hit + 1].op_str == "r1, [r4, #4]", \
        "site's second store is [r4,#4]; #0x20 clobbers the entry four slots ahead"


def test_epilogue_returns_through_the_saved_lr(blob):
    """push {r0-r4,lr} leaves six words on the stack: an 'add sp,#0x18; pop {pc}' epilogue
    skips all six and pops the CALLER's stack word into pc (the 2026-12-16 shipped defect:
    every hit/miss returned to garbage). Both paths must end in pop {r0-r4,pc} (or an
    equivalent add sp,#0x14; pop {pc}) so pc comes from the saved lr slot."""
    insns = disasm(blob)
    assert insns[0].mnemonic == "push", "gate must start by pushing the site's regs"
    pops = [(n, i) for n, i in enumerate(insns) if i.mnemonic == "pop"]
    assert len(pops) == 2, "both gate paths need an epilogue"
    for n, i in pops:
        assert i.op_str == "{r0, r1, r2, r3, r4, pc}", \
            "epilogue at %#x pops %s: pc must come from the saved lr" % (i.address, i.op_str)
        prev = insns[n - 1]
        assert not (prev.mnemonic == "add" and prev.op_str == "sp, #0x18"), \
            "epilogue at %#x skips the pushed words before pop {pc}" % i.address
    assert not any(i.mnemonic == "add" and i.op_str == "sp, #0x18" for i in insns), \
        "add sp,#0x18 anywhere in the gate mis-pops the return"


def test_miss_restores_r0_r3_then_chains_to_sibling(blob):
    insns = disasm(blob)
    bl = [i for i in insns if i.mnemonic == "bl"]
    assert len(bl) == 1 and int(bl[0].op_str.lstrip("#"), 16) == MISS
    n = insns.index(bl[0])
    restored = [insns[n - 4 + k].op_str for k in range(4)]
    assert restored == ["r0, [sp]", "r1, [sp, #4]", "r2, [sp, #8]", "r3, [sp, #0xc]"], restored


def test_site_row_rechains_through_gate_from_sibling_bl():
    rs = rows()
    off, old, new = rs[1]
    assert off == SITE - 0x08000000
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    i = next(md.disasm(old, SITE))
    assert i.mnemonic == "bl" and int(i.op_str.lstrip("#"), 16) == SIBLING
    j = next(md.disasm(new, SITE))
    assert j.mnemonic == "bl" and int(j.op_str.lstrip("#"), 16) == HOOK

def test_proof_stub_tail_jumps_to_sibling_and_stays_out_of_tsv(tmp_path):
    """--proof-stub must emit `b SIBLING`, not `bl`: the sibling ends in pop {pc}, so a bl
    stub returns into the zero pad at 0x08072794 and nop-slides into a crash (every
    route frame black on the proof ROM, pass-179 2026-12-16)."""
    import importlib.util
    import sys

    rom = bytearray(0x1000000)
    rom[SITE - 0x08000000:SITE - 0x08000000 + 4] = bytes.fromhex("6cf02cfc")
    rom[SIBLING - 0x08000000:SIBLING - 0x08000000 + 4] = bytes.fromhex("1fb500bd")
    src = tmp_path / "synth.gba"
    src.write_bytes(bytes(rom))
    out = tmp_path / "out.gba"
    tsv = tmp_path / "hook.tsv"
    spec = importlib.util.spec_from_file_location(
        "ring_hook_builder", os.path.join(ROOT, "work", "gfx", "p179",
                                          "build_ring_oam_hook.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    argv = sys.argv
    try:
        sys.argv = ["build_ring_oam_hook.py", "--rom", str(src), "--out", str(out),
                    "--tsv", str(tsv), "--proof-stub"]
        mod.main()
    finally:
        sys.argv = argv
    made = out.read_bytes()
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    i = next(md.disasm(made[MISS - 0x08000000:MISS - 0x08000000 + 4], MISS))
    assert i.mnemonic == "b", "proof stub must tail-jump, not bl (return would slide nops)"
    assert int(i.op_str.lstrip("#"), 16) == SIBLING
    assert made[MISS - 0x08000000 + 2:MISS - 0x08000000 + 4] == b"\x00\x00"
    stub_hex = made[MISS - 0x08000000:MISS - 0x08000000 + 2].hex()
    assert stub_hex not in tsv.read_text(), "stub must never enter the stage tsv"
