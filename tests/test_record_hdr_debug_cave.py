"""Gate for the gate-design probe cave in tools/build_record_hdr_hook.py --debug.

The debug cave is scratch-only (work/qa/record_hdr_debug.tsv, never wired into
build.py), but a wrong ring stride or offset in the emitted bytes would silently
poison every future gate-design run that reads the EWRAM ring, so the emitted
cave is decoded here and its contract pinned: ring base 0x02030000 with a
44-byte tuple stride and 512-tuple wrap, 11 stores per tuple at [r5,#0..#40],
the epilogue replay, and a register-free B.W return (a BL here would clobber
the caller's lr and reset the game, as the shipping site proved).
"""
import os
import struct

import pytest
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROM = os.path.join(ROOT, "rom", "Hikaru no Go (Japan).gba")
TSV = os.path.join(ROOT, "work", "qa", "record_hdr_debug.tsv")

SITE = 0x08025478
SITE_RET = 0x0802547C
CAVE = 0x0809FF30
RING = 0x02030000
RING_STRIDE = 44
RING_COUNT = 512


@pytest.fixture(scope="module")
def rows():
    if not os.path.exists(TSV):
        pytest.skip("debug TSV absent (run build_record_hdr_hook.py --debug)")
    data = []
    for line in open(TSV, encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        off, old, new = line.rstrip("\n").split("\t")
        data.append((int(off), bytes.fromhex(old), bytes.fromhex(new)))
    assert len(data) == 2, "expected gate + cave rows"
    return data


def test_debug_gate_is_lr_safe_to_the_cave(rows):
    off, old, new = rows[0]
    assert off == SITE - 0x08000000
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    ins = list(md.disasm(new, SITE))
    assert len(ins) == 1 and ins[0].mnemonic != "bl", ins
    assert int(ins[0].op_str.replace("#", ""), 16) == CAVE, ins[0]


def test_debug_cave_stores_the_tuple_and_wraps_the_ring(rows):
    off, old, new = rows[1]
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    ins = list(md.disasm(new, CAVE))
    # 11 stores into the slot at [r5,#0]..[r5,#40]: the tuple layout the
    # ring reader in the pass entry decodes
    def _off(i):
        mem = i.op_str.split(",", 1)[1].lstrip()
        if not mem.startswith("[r5"):
            return None
        if "#" in mem:
            return int(mem.split("#")[1].split("]")[0], 0)
        return 0  # capstone renders [r5, #0] as bare [r5]
    stores = sorted(o for o in (_off(i) for i in ins
                                if i.mnemonic == "str") if o is not None)
    assert stores == list(range(0, 44, 4)), stores
    # ring base + wrap count live in the literal pool: the pool is the tail
    # after 4-aligned code; code ends with the b.w return
    ret_at = None
    addr = CAVE
    for i in ins:
        if i.mnemonic in ("b", "b.w") and int(i.op_str.replace("#", ""), 16) == SITE_RET:
            ret_at = i.address
        addr += i.size
    assert ret_at is not None, "no b.w return to the epilogue"
    pool_start = (ret_at + 4 + 3) & ~3
    pool = struct.unpack("<4I", new[pool_start - CAVE:pool_start - CAVE + 16])
    # pool binds in placeholder order: S0 sentinel addr, ring base, wrap count,
    # S1 sentinel addr (sentinels prove cave execution in the bisect probe)
    assert list(pool) == [0x0203F000, RING, RING_COUNT, 0x0203F004], pool
    # stride 44 must be encoded as *4 + *8 + *32 of the index
    ops = [i.mnemonic for i in ins[:12]]
    assert ops.count("lsls") == 3, ops
    assert sum(m.startswith("adds") for m in ops) >= 3, ops