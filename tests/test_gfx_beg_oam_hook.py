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
TRAMP_OFF = 0x08072674 - 0x08000000  # 468596: free-space trampoline blob
TRAMP = 0x08072674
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
    assert bls == [TRAMP], \
        "hook bl does not target the trampoline %#x: %s" % (TRAMP, bls)


def test_pool_carries_scene_and_staging_base():
    _, blob = _rows()[TRAMP_OFF]
    assert len(blob) >= 12
    scene, base, _look = struct.unpack("<3I", blob[-12:])
    assert scene == SCENE, "pool scene word %#x, expected %#x" % (scene, SCENE)
    assert base == BASE_TBL, "pool staging base %#x, expected %#x" % (base, BASE_TBL)


def test_xlookup_pins_jp_static_positions():
    _, blob = _rows()[TRAMP_OFF]
    # the literal pool's third word points at the XLOOKUP table
    _scene, _base, look_addr = struct.unpack("<3I", blob[-12:])
    xs_off = look_addr - TRAMP
    assert 0 <= xs_off and xs_off + 8 <= len(blob), \
        "XLOOKUP pointer %#x outside the blob" % look_addr
    hs = struct.unpack("<4H", blob[xs_off:xs_off + 8])
    got = [h & 0xFF for h in hs]
    assert got == list(JP_X), \
        ("XLOOKUP pins OAM slot 12-15 X positions %s, expected JP static %s -- the "
         "beginner page would get wrong X (stray fragment / erased left column)"
         % (got, list(JP_X)))