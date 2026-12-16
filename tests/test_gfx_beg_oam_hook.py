"""pass-174 gate for work/gfx/p174/build_beg_oam_hook.py (the beginner-page OAM
slot 12-15 X pin).

The hook stage retargets the pass-168s C3 ``bl cave`` at 0x08005E18 to a
free-space trampoline (0x08072674) that -- gated on the beginner-page scene word
0x02007D5E (== 4 on the beg page, 0 on ring/transition) and the ring fallback
fingerprint -- rewrites OAM staging slots 12-15 X to JP's static positions
59/27/2/0, leaving Y/attr and the ring page untouched.

The plausible user-visible regression these tests guard against is the hook
pinning the WRONG X into those slots -- e.g. the ring-page stride-10 fallback
119/129/139/149 -- which resurrects the stray fragment near (137,101) and leaves
the JP left vertical column erased on the beginner page. They pin the emitted
bytes so that cannot ship silently.

Pass-180 added the freeplay gate: a scene-word gate cannot see the freeplay
(0x02007D5E reads 0 there too), so the trampoline skips the cave per entry, on
the staging tilemap word (w1 at r4+4): the freeplay panel rows carry w1 in
0xEC0-0xED4 and the tab row 0x8010-0x8024 (measured work/qa/p180/probe/
st_fp.wram.bin), ranges disjoint from ring/name-entry/beginner. On a hit the
trampoline performs the hook site's original two stores (str r0,[r4] and
str r1,[r4,#4]) instead of the cave, restoring JP's in-match panel layout
(the crushed speaker band). test_fp_rows_skip_cave_with_original_stores pins
all five range checks ahead of the bl, that their blo lands on the single
skip label carrying the original store pair, and that the pool carries the
range constants.

Pass-180 relocation (Main+SSG arbitration): the gate moved from 0x08072674 to
0x08072790 so the ring gate (0x08072700) and this gate both fit the free run;
the hook-site bl now targets the dead pad 0x08072674 and ring_oam_hook.tsv
row 1 (old bytes = this bl's new word) chains the site on to 0x08072700.
"""
import os
import struct
import subprocess
import sys

import pytest
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILDER = os.path.join(ROOT, "work", "gfx", "p174", "build_beg_oam_hook.py")
TSV = os.path.join(ROOT, "patches", "beg_oam_hook.tsv")

HOOK_OFF = 0x08005E18 - 0x08000000   # 24088: the pass-168s C3 bl-cave site
DEADPAD = 0x08072674                 # dead pad the hook bl hits; ring row1 chains past it
TRAMP_OFF = 0x08072790 - 0x08000000  # 468880: relocated gate blob
TRAMP = 0x08072790
CAVE = 0x08072628                   # pass-168s C3 pitch-10 cave the gate guards
SCENE = 0x02007D5E                   # beginner-page scene word (4 on beg, 0 on ring)
BASE_TBL = 0x02005FD8                # OAM staging table the cave indexes
CAP7_BL = bytes.fromhex("6cf006fc")  # the bl-cave the nameentry_cap7 stage installs
JP_X = (59, 27, 2, 0)                # JP static X positions, OAM slots 12-15


@pytest.fixture(scope="module", autouse=True)
def _regen():
    """Regenerate patches/beg_oam_hook.tsv from the builder when the (gitignored)
    builder is present, so the gate also exercises the generator and keeps builder
    and artifact in sync. The builder is deterministic, so in a correct tree this
    leaves the committed file byte-identical. When the builder is absent (fresh
    clone), the committed TSV is verified as-is."""
    if os.path.exists(BUILDER):
        subprocess.run([sys.executable, "-X", "utf8", BUILDER],
                       check=True, capture_output=True)


def _rows():
    out = {}
    with open(TSV, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            off, old, new = line.split("\t")
            out[int(off)] = (bytes.fromhex(old), bytes.fromhex(new))
    return out


def test_hook_bl_targets_trampoline():
    old, new = _rows()[HOOK_OFF]
    assert old == CAP7_BL, \
        "hook site 0x%X is not the cap7 bl-cave (old bytes %s)" % (HOOK_OFF, old.hex())
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    bls = [int(i.op_str.lstrip("#"), 0)
           for i in md.disasm(new, 0x08000000 + HOOK_OFF) if i.mnemonic == "bl"]
    assert bls == [DEADPAD], \
        ("hook bl does not target dead pad %#x (ring row1 old bytes must equal its "
         "new word): %s" % (DEADPAD, bls))


FP_PANEL_LO, FP_PANEL_HI = 0xEC0, 0xED4
FP_TAB_LO, FP_TAB_HI = 0x8010, 0x8024


def test_fp_rows_skip_cave_with_original_stores():
    _, blob = _rows()[TRAMP_OFF]
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    ins = list(md.disasm(blob, TRAMP))
    by_addr = {i.address: i for i in ins}
    bl = next(i for i in ins if i.mnemonic == "bl")
    assert int(bl.op_str.lstrip("#"), 0) == CAVE, \
        "first bl is not the cave call: %s" % bl.op_str
    gate = ins[:ins.index(bl)]
    # skip block first (w1 loaded once into r5), then five checks:
    # ldr const, subs, cmp #span, blo skip
    assert [i.mnemonic for i in gate] == \
        ["push", "str", "str", "b", "ldr"] + ["ldr", "subs", "cmp", "blo"] * 5, \
        "cave call is not preceded by the five freeplay range gates: %s" % \
        [(i.mnemonic, i.op_str) for i in gate]
    skip_addrs = {int(gate[i].op_str.lstrip("#"), 0) for i in (8, 12, 16, 20, 24)}
    assert len(skip_addrs) == 1, \
        "range gates branch to different skip targets: %s" % sorted(skip_addrs)
    addr = skip_addrs.pop()
    assert addr < bl.address, "skip block must sit before the bl cave"
    pair = [(by_addr[addr].mnemonic, by_addr[addr].op_str),
            (by_addr[addr + 2].mnemonic, by_addr[addr + 2].op_str)]
    assert pair == [("str", "r0, [r4]"), ("str", "r1, [r4, #4]")], \
        ("skip path %#x is not the hook site's original store pair: %s -- "
         "freeplay panel/tab rows would lose their engine layout" % (addr, pair))
    # the range constants the gates compare against must come from the pool
    pool = len(blob) - 32
    want = (TRAMP + pool + 12, TRAMP + pool + 16)   # FP_LO, FP_TAB words
    got = tuple((gate[i].address + 4 & ~3) +
                int(gate[i].op_str.split("[pc, ")[1].rstrip("]").lstrip("#"), 0)
                for i in (5, 9))
    assert got == want, "gate constants load %#x/%#x, expected pool words %#x/%#x" % \
        (got + want)
    fp_lo, fp_tab = struct.unpack("<II", blob[pool + 12:pool + 20])
    assert fp_lo == FP_PANEL_LO and fp_tab == FP_TAB_LO, \
        "pool ranges %#x/%#x, expected %#x and %#x" % (fp_lo, fp_tab, FP_PANEL_LO, FP_TAB_LO)
    # the span each gate accepts must cover the measured row words
    spans = tuple(gate[i].op_str for i in (7, 11, 15, 19, 23))
    assert spans == ("r2, #0x14", "r2, #0x14", "r2, #0x49", "r2, #1", "r2, #1"), \
        "gate span wrong: %s" % (spans,)
    assert FP_PANEL_HI - FP_PANEL_LO == 0x14 and FP_TAB_HI - FP_TAB_LO == 0x14


def test_pool_carries_scene_and_staging_base():
    _, blob = _rows()[TRAMP_OFF]
    assert len(blob) >= 32
    scene, base, _look, _fp_lo, _fp_tab, _spk, _s2, _s3 = struct.unpack("<8I", blob[-32:])
    assert scene == SCENE, "pool scene word %#x, expected %#x" % (scene, SCENE)
    assert base == BASE_TBL, "pool staging base %#x, expected %#x" % (base, BASE_TBL)


def test_xlookup_pins_jp_static_positions():
    _, blob = _rows()[TRAMP_OFF]
    # the literal pool's third word points at the XLOOKUP table
    _scene, _base, look_addr, *_ = struct.unpack("<8I", blob[-32:])
    xs_off = look_addr - TRAMP
    assert 0 <= xs_off and xs_off + 8 <= len(blob), \
        "XLOOKUP pointer %#x outside the blob" % look_addr
    hs = struct.unpack("<4H", blob[xs_off:xs_off + 8])
    got = [h & 0xFF for h in hs]
    assert got == list(JP_X), \
        ("XLOOKUP pins OAM slot 12-15 X positions %s, expected JP static %s -- the "
         "beginner page would get wrong X (stray fragment / erased left column)"
         % (got, list(JP_X)))