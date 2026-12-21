"""Gate for the gate-design probe cave in tools/build_caret_hook.py --debug.

The debug cave is scratch-only (never wired into build.py), but a wrong offset in
its keystone source is exactly the bug class that bites whoever wires it next: a
bne that misses the shared path transforms every object's band X (corrupt scenes
outside name entry), a literal at the wrong slot parks garbage in WRAM. The test
decodes the EMITTED bytes with capstone and checks the documented contract, so an
encoder slip fails here instead of on-screen.

Contract (docs: docs/passes/pass-208-*.md):
  object0 (r5 == SHADOW_OBJ0) parks r6 / r1 / bandoff / r5 at DEBUG_BASE first;
  every other object falls through to the untouched shared path;
  the 16 px -> 8 px transform (r1 = (r1+90)>>1) runs only on the object0 path.
"""
import os
import subprocess
import sys

import pytest
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILDER = os.path.join(ROOT, "tools", "build_caret_hook.py")
ROM = os.path.join(ROOT, "rom", "Hikaru no Go (Japan).gba")

CAVE = 0x0809FF48
CAVE_LEN = 48
SHADOW_OBJ0 = 0x02005F98
DEBUG_BASE = 0x02001000


@pytest.fixture(scope="module")
def cave(tmp_path_factory):
    if not os.path.exists(ROM):
        pytest.skip("base ROM absent")
    # private TSV path: module fixture runs in every xdist worker, and the
    # shared work/qa path raced (two builders interleaving one file).
    debug_tsv = str(tmp_path_factory.mktemp("caret") / "caret_u5_debug.tsv")
    subprocess.run([sys.executable, BUILDER, "--debug", "--debug-out", debug_tsv],
                   check=True, capture_output=True)
    with open(debug_tsv) as f:
        rows = [ln for ln in f.read().splitlines() if not ln.startswith("#")]
    off, old_hex, new_hex = rows[0].split("\t")
    assert int(off) == CAVE - 0x08000000
    assert len(new_hex) == CAVE_LEN * 2
    return bytes.fromhex(new_hex)


def _disasm(cave):
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    md.detail = False
    return list(md.disasm(cave[:CAVE_LEN - 8], CAVE))


CONTRACT = (
    ("ldr", "r2,[pc,#0x24]"),        # SHADOW_OBJ0 literal
    ("cmp", "r5,r2"),
    ("bne", None),                   # object0 only; target checked below
    ("ldr.w", "r2,[pc,#0x22]"),      # DEBUG_BASE literal
    ("ldrsh.w", "r0,[r6,#2]"),
    ("str", "r6,[r2]"),              # park r6 (band record)
    ("strh", "r0,[r2,#8]"),          # park bandoff
    ("str", "r1,[r2,#4]"),           # park pre-transform X
    ("str", "r5,[r2,#0xc]"),         # park shadow slot (self-check)
    ("adds", "r1,#0x5a"),            # the 16 px -> 8 px transform
    ("lsrs", "r1,r1,#1"),
    ("ldrsh.w", "r0,[r6,#2]"),       # shared path entry
    ("orrs", "r0,r1"),
    ("strh", "r0,[r5,#2]"),
    ("bx", "lr"),
)


def test_debug_cave_decodes_to_the_documented_sequence(cave):
    ins = _disasm(cave)
    end = next(i for i in ins if i.mnemonic == "bx")
    got = [(i.mnemonic, i.op_str.replace(" ", ""))
           for i in ins[:ins.index(end) + 1]]
    assert len(got) == len(CONTRACT)
    for (mnem, ops), (want_m, want_ops) in zip(got, CONTRACT):
        assert mnem == want_m
        if want_ops is not None:
            assert ops == want_ops, (mnem, ops, want_ops)


def test_debug_cave_bne_lands_on_the_shared_path(cave):
    """A bne that misses orrs_path transforms every object: corrupt scenes
    outside name entry. The target must be the shared path's ldrsh r0,[r6,#2]."""
    ins = _disasm(cave)
    bne = ins[2]
    # THUMB branch targets print as absolute with or without a leading '#'
    # depending on capstone version: take the last hex token, strip '#'.
    target = int(bne.op_str.split()[-1].lstrip("#"), 16)
    # shared path = the second ldrsh r0,[r6,#2], after the transform
    ldrsh_addrs = [i.address for i in ins
                   if i.mnemonic.startswith("ldrsh")
                   and i.op_str.replace(" ", "") == "r0,[r6,#2]"]
    assert len(ldrsh_addrs) == 2, ldrsh_addrs
    assert target == ldrsh_addrs[1], (hex(target), hex(ldrsh_addrs[1]))
    assert target > bne.address + 4  # the transform is inside the taken branch


def test_debug_cave_literals_at_the_declared_slots(cave):
    import struct
    shadow, base = struct.unpack_from("<II", cave, CAVE_LEN - 8)
    assert shadow == SHADOW_OBJ0
    assert base == DEBUG_BASE