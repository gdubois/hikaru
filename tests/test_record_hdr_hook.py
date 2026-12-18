"""Gate for patches/record_hdr_hook.tsv (tools/build_record_hdr_hook.py, pass 209).

The hook rewrites the row builder's epilogue (0x08025478) on every scene that
reaches it: a wrong branch sense appends the saved name into unrelated scenes'
row buffers, a dropped append or a changed cap brings back the record screen's
2-glyph Name row, and a literal at the wrong slot parks garbage in WRAM. The
test decodes the COMMITTED emitted bytes with capstone and checks the
documented contract, so an encoder slip fails here instead of on-screen.

Contract (docs/passes/pass-209-*.md):
  site gate: one THUMB BL to the cave, replacing ldr r0,[r4,#4]; adds r0,#1;
  cave: gated on DE18[0] == 0x082CF1DC (record row-0 script ROM pointer),
  appends " " + the saved name (0x0200B154) after seg1's NUL in the row
  buffer (0x0200DFF8), content-idempotent, then writes cap 7 to the row-0
  descriptor (0x02010894+0x12); replays the two epilogue instructions and
  returns to 0x0802547C; r4 survives (the replay reads it), nothing else is
  preserved because r5-r7 are dead at the site and the builder returns via
  pop {r1}; bx r1.
"""
import os
import struct
import subprocess
import sys

import pytest
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROM = os.path.join(ROOT, "rom", "Hikaru no Go (Japan).gba")
TSV = os.path.join(ROOT, "patches", "record_hdr_hook.tsv")

# The stage is UNREGISTERED while its gate field is undetermined (pass 212
# attribution: a registered hook with the wrong gate black-freezes every build);
# the emitted TSV then lives in work/qa/. Skip, do not delete: the test is the
# contract the re-registration commit must satisfy.
pytestmark = pytest.mark.skipif(
    not os.path.exists(TSV),
    reason="record_hdr_hook.tsv unregistered; re-added at the registration commit",
)

SITE = 0x08025478
SITE_RET = 0x0802547C
CAVE = 0x0809FF30
DE18 = 0x0200DE18
ROW0_SCRIPT_ROM = 0x082CF1DC
ROW_BUF = 0x0200DFF8
NAME_BUF = 0x0200B154
ROW0_DESC = 0x02010894
CAP = 7
POOL = [DE18, ROW0_SCRIPT_ROM, ROW_BUF, NAME_BUF, ROW0_DESC]


@pytest.fixture(scope="module")
def rows():
    if not os.path.exists(ROM):
        pytest.skip("base ROM absent")
    data = []
    for line in open(TSV, encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        off, old, new = line.rstrip("\n").split("\t")
        data.append((int(off), bytes.fromhex(old), bytes.fromhex(new)))
    assert len(data) == 2, "expected gate + cave rows"
    return data


@pytest.fixture(scope="module")
def rom(rows):
    base = open(ROM, "rb").read()
    for off, old, _ in rows:
        assert base[off:off + len(old)] == old, "old hex drifted at %#x" % off
    return base


def _disasm(cave, code_len):
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    md.detail = False
    return list(md.disasm(cave[:code_len], CAVE))


def _code_len(cave):
    # code = everything before the 4-aligned literal pool at the tail, minus
    # the 0x0000 alignment pad (the last real instruction is the b.w return)
    pool_start = len(cave) - 4 * len(POOL)
    while pool_start % 2 == 0 and cave[pool_start - 2:pool_start] == b"\x00\x00":
        pool_start -= 2
    return pool_start


def test_site_gate_is_one_lr_safe_branch_to_the_cave(rows):
    off, old, new = rows[0]
    assert off == SITE - 0x08000000
    assert old == bytes.fromhex("60680130"), "site no longer the 2-instr epilogue"
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    ins = list(md.disasm(new, SITE))
    assert len(ins) == 1, ins
    # BL is forbidden here: lr at the site holds the CALLER's return address
    # (the builder returns via bx r1, the caller via bx lr), so a BL sends the
    # caller into the middle of the epilogue and resets the game (measured on
    # crt_record: Konami logo by f5000). The gate must be a register-free
    # 4-byte B.W.
    assert ins[0].mnemonic != "bl", "BL at the site clobbers the caller's lr"
    tgt = int(ins[0].op_str.replace("#", ""), 16)
    assert tgt == CAVE, "gate branches to %#x, not the cave" % tgt


def test_cave_gates_on_the_record_scene(rows):
    off, old, new = rows[1]
    code_len = _code_len(new)
    ins = _disasm(new, code_len)
    assert sum(i.size for i in ins) == code_len, "cave code has an undecodable half"
    assert ins[-1].mnemonic in ("b", "b.w"), ins[-1]
    assert int(ins[-1].op_str.replace("#", ""), 16) == SITE_RET, ins[-1]
    # the gate compares DE18[0] against the record row-0 script ROM pointer
    ops = [(i.mnemonic, i.op_str) for i in ins]
    assert ("cmp", "r0, r1") in ops, "gate compare missing"
    # the gate bne (the one right after the gate compare) must skip the whole
    # append block and land on the epilogue replay
    gate_at = ops.index(("cmp", "r0, r1"))
    bne = ins[gate_at + 1]
    assert bne.mnemonic == "bne", "gate compare is not followed by a branch"
    tgt = int(bne.op_str.lstrip("#"), 16)
    replay = [i for i in ins if i.mnemonic == "ldr" and i.op_str.endswith("[r4, #4]")]
    assert len(replay) == 1, "epilogue replay missing"
    assert tgt == replay[0].address, "gate branch does not land on the replay"
    # the append block sits between the gate and the replay
    append_at = [i.address for i in ins if i.mnemonic == "strb" and "[r5, r6]" in i.op_str]
    assert append_at, "name-append store missing"
    assert min(append_at) > bne.address and max(append_at) < replay[0].address


def test_cave_appends_space_then_name_idempotently(rows):
    off, old, new = rows[1]
    ins = _disasm(new, _code_len(new))
    ops = [(i.mnemonic, i.op_str) for i in ins]
    # space write before the copy loop
    assert ("movs", "r0, #0x20") in ops, "separator write missing"
    # copy loop: ldrb from name, strb into row buffer, counter compare
    assert ("ldrb", "r1, [r7, r3]") in ops and ("strb", "r1, [r5, r6]") in ops
    assert ("cmp", "r3, r2") in ops and any(m == "blo" for m, _ in ops)
    # NUL re-termination after the copy
    tail = ops[ops.index(("ldrb", "r1, [r7, r3]")):]
    assert ("movs", "r1, #0") in tail and ("strb", "r1, [r5, r6]") in tail
    # idempotence: seg1 ending 0x20 + name[0] skips the append
    assert ("cmp", "r0, #0x20") in ops, "idempotence check missing"


def test_cave_writes_cap_7_to_the_row0_descriptor(rows):
    off, old, new = rows[1]
    ins = _disasm(new, _code_len(new))
    ops = [(i.mnemonic, i.op_str) for i in ins]
    assert ("movs", "r1, #%d" % CAP) in ops, "cap value drifted from %d" % CAP
    assert ("strb", "r1, [r0, #0x12]") in ops, "cap store missing"


def test_cave_literals_at_the_declared_slots(rows):
    off, old, new = rows[1]
    pool = struct.unpack("<%dI" % len(POOL), new[-4 * len(POOL):])
    assert list(pool) == POOL, "literal pool drifted: %r" % (pool,)


def test_cave_space_is_free_in_the_base_rom(rom, rows):
    off, old, new = rows[1]
    assert rom[off:off + len(new)] == old, "cave overwrites non-zero base bytes"
