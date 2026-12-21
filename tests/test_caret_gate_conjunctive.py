"""Pass-215 U6 pin: the shipping caret-hook cave (patches/caret_u5_hook.tsv)
must stay a CONJUNCTIVE gate and stay 16-bit Thumb-1.

Three consumer-visible contracts, each one a shipped break:
- U5 (pass 206): object0 X in the caret family (90 + 16*slot) is re-rendered at
  the 8 px glyph pitch ((x + 90) >> 1). Lose this and the name-entry caret
  drifts +8 px per committed slot.
- U6 (pass 215): the cave must NOT touch object0 X outside the caret family.
  The beg page's TERRITORY label lives in object0 with X 192; the pass-206
  object0-only gate halved it to 141 and overlapped the neighbour slot into
  the "TORY|IERRY" garble (work/qa/shots/_beg_terr8b.png).
- ARMv4T legality: every code halfword must decode as 16-bit Thumb-1. keystone
  encodes `ands r2, r1, #15` as a 32-bit pair by default; the GBA CPU traps on
  it and every page reaching the builder store black-screens.
"""
import importlib.util
import struct
import sys
from pathlib import Path

import pytest
from capstone import CS_ARCH_ARM, CS_MODE_THUMB, Cs

ROOT = Path(__file__).resolve().parents[1]
TSV = ROOT / "patches" / "caret_u5_hook.tsv"
CAVE_ADDR = 0x0809FF48
SHADOW_OBJ0 = 0x02005F98


def _cave_bytes():
    rows = [ln.split("\t") for ln in TSV.read_text().splitlines()
            if ln.strip() and not ln.startswith("#")]
    assert len(rows) == 2, rows
    assert len(rows[1]) == 3
    return bytes.fromhex(rows[1][2])


def _disasm(data):
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    return list(md.disasm(data, CAVE_ADDR))


def _operand(regs, op):
    op = op.strip()
    if op.startswith("#"):
        return int(op[1:], 0)
    return regs[op]


def _run_cave(r0, r1, r5, desc_y=7):
    """Execute the cave's code bytes against a tiny register model; return the
    halfword stored by strh r0,[r5,#2]. desc_y is desc[4] (the y anchor the
    cave reads through r10); 7 is the name band, 56 the dialog."""
    data = _cave_bytes()
    insns = _disasm(data[:-4])
    addr_to_idx = {i.address: n for n, i in enumerate(insns)}
    regs = {"r0": r0, "r1": r1, "r2": 0, "r5": r5, "r10": 0x03006E60}
    mem = {regs["r10"] + 4: desc_y}
    stored = []
    z = 0
    n = 0
    while n < len(insns):
        ins = insns[n]
        m = ins.mnemonic
        ops = [o.strip() for o in ins.op_str.split(",")] if ins.op_str else []
        if m in ("ldr", "ldr.w"):  # pc-relative pool load, or desc[4] via r10
            if ops[1].startswith("[pc"):
                off = ((ins.address + 4) & ~3) + int(ops[2].lstrip("#").rstrip("]"), 0)
                regs[ops[0]] = struct.unpack("<I", data[off - CAVE_ADDR:off - CAVE_ADDR + 4])[0]
            else:  # ldr rX, [rY, #imm]
                regs[ops[0]] = mem[regs[ops[1].lstrip("[").strip()]
                    + int(ops[2].lstrip("#").rstrip("]"), 0)]
        elif m == "mov":  # mov rX, rY (desc[4] load goes through r3: ARMv4T has no Thumb-2)
            regs[ops[0]] = _operand(regs, ops[1])
        elif m == "cmp":
            z = 1 if _operand(regs, ops[0]) == _operand(regs, ops[1]) else 0
        elif m == "bne":
            if z == 0:
                n = addr_to_idx[int(ops[0].lstrip("#"), 0)]
                continue
        elif m == "lsls" or m == "lsrs":
            v = _operand(regs, ops[1])
            sh = int(ops[2].lstrip("#"), 0)
            v = (v << sh) & 0xFFFFFFFF if m == "lsls" else v >> sh
            regs[ops[0]] = v
            z = 1 if v == 0 else 0
        elif m == "adds":  # adds rX, #imm
            v = (regs[ops[0]] + int(ops[1].lstrip("#"), 0)) & 0xFFFFFFFF
            regs[ops[0]] = v
            z = 1 if v == 0 else 0
        elif m == "orrs":
            v = regs[ops[0]] | regs[ops[1]]
            regs[ops[0]] = v
            z = 1 if v == 0 else 0
        elif m == "strh":
            stored.append(regs["r0"] & 0xFFFF)
        elif m == "bx":
            break
        else:
            pytest.fail("unhandled cave mnemonic: " + m)
        n += 1
    assert len(stored) == 1, stored
    return stored[0]


def test_cave_is_thumb1_except_desc_load():
    # Pure Thumb-1: ARMv4T has no Thumb-2 (a 32-bit LDR.W decodes as a BL
    # pair; pass 239: intro looped forever with it). r10 is a high register,
    # so the desc[4] load goes through r3 (mov r3, r10; ldr r2, [r3, #4]).
    data = _cave_bytes()
    wide = [ins for ins in _disasm(data[:-4]) if ins.size != 2]
    assert wide == [], wide
    assert "mov r3, r10" in [f"{i.mnemonic} {i.op_str}" for i in _disasm(data[:-4])]
    assert data[-4:] == struct.pack("<I", SHADOW_OBJ0)


def test_beg_label_family_slot_passes_untouched():
    # U6: beg TERRITORY label slot, X 192 (192 & 15 == 0): no transform.
    assert _run_cave(0x12340000, 192, SHADOW_OBJ0) == 192
    # and the other beg-page object0 X measured on scratch (172 -> 12 family? no:
    # 172 & 15 == 12) stays untouched.
    assert _run_cave(0, 172, SHADOW_OBJ0) == 172


def test_caret_family_still_transformed():
    # U5: caret slots 90 + 16*s re-render at (x + 90) >> 1 = 90 + 8*s.
    assert _run_cave(0, 90, SHADOW_OBJ0) == 90
    assert _run_cave(0, 122, SHADOW_OBJ0) == 106
    assert _run_cave(0, 138, SHADOW_OBJ0) == 114


def test_non_family_object0_and_other_slots_untouched():
    # options X 8 and other object0 writes are not caret family.
    assert _run_cave(0, 8, SHADOW_OBJ0) == 8
    # other object slots are never transformed regardless of X.
    assert _run_cave(0, 122, 0x02005FA0) == 122


def test_dialog_first_cell_untouched():
    # The dialog's first cell: desc[0] 158 + band offset 12 = newX 170
    # (170 & 15 == 10, so the family gate alone fires) but desc[4] == 56.
    # The desc[4] gate must leave it at 170; the old family-only gate drew
    # it at (170 + 90) >> 1 = 130, hidden under the menu.
    assert _run_cave(0, 170, SHADOW_OBJ0, desc_y=56) == 170
    # Same X with the band anchor still transforms (caret family proof).
    assert _run_cave(0, 170, SHADOW_OBJ0, desc_y=7) == 130


def test_tsv_matches_builder_output():
    spec = importlib.util.spec_from_file_location(
        "build_caret_hook", ROOT / "tools" / "build_caret_hook.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert _cave_bytes() == mod.build_cave()