#!/usr/bin/env python3
"""record_hdr_hook: record-screen Name-row re-append + cap-7 (open bug, pass 209).

The record screen's row-0 line ("Name /Rank /Total ...") is assembled per scene
entry by the shared row builder (0x080250E0..0x0802548E): a full-width space
fill, then the label string copied at the row-buffer write offset, then the
saved-name append. Measured on the EN build (work/gfx/p209, f7944 watchpoint +
f9500 dumps): the name append produces nothing in the final WRAM row buffer -
seg1 ends at the label NUL ("N" stopgap alone) while JP carries label+name -
and the row descriptor's per-row glyph cap ([rd+0x12], EN 2 vs JP 7) would clip
even a corrected seg1 back to 2 glyphs.

Fix: hook the builder epilogue (0x08025478, the single exit that runs after a
row script has been assembled). In a cave gated on the record scene
(DE18 row-0 script ROM pointer == 0x082CF1DC):
  * append " " + the saved name (0x0200B154, NUL-terminated, <=16 bytes) after
    seg1's NUL in the row buffer (0x0200DFF8), then re-terminate;
  * set the row-0 descriptor cap (0x02010894+0x12) to 7, the JP value.
The append is content-idempotent (skips when seg1 already ends in 0x20 followed
by the name's first byte), so repeat epilogue firings cannot double-append.
The original epilogue instructions (ldr r0,[r4,#4]; adds r0,#1) are replayed
before returning to 0x0802547C.

Emits patches/record_hdr_hook.tsv (2 rows: the site gate + the cave). Every old
hex is verified byte-exact against rom/Hikaru no Go (Japan).gba and every new
halfword is decoded with capstone (ARMv4T / Thumb-1, no T32). Proven on scratch
+ LLM vision: docs/passes/pass-209-*.md.
"""
import argparse
import os
import struct
import sys

from keystone import Ks, KS_ARCH_ARM, KS_MODE_THUMB
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(ROOT, ".."))
BASE = os.path.join(REPO, "rom", "Hikaru no Go (Japan).gba")
OUT = os.path.join(REPO, "patches", "record_hdr_hook.tsv")

SITE = 0x08025478            # builder epilogue: ldr r0,[r4,#4]; adds r0,#1
SITE_OLD = bytes.fromhex("60680130")
SITE_RET = 0x0802547C        # instruction after the 4-byte gate
CAVE = 0x0809FF30            # zero run past caret_cave_9ff00 (ends 0x0809FF29)

DE18 = 0x0200DE18            # row staging table base
ROW0_SCRIPT_ROM = 0x082CF1DC  # record row-0 script ROM pointer (scene gate)
ROW_BUF = 0x0200DFF8         # record row-0 line buffer
NAME_BUF = 0x0200B154        # saved-name buffer (keypad copy)
ROW0_DESC = 0x02010894 # record row-0 descriptor (cap at +0x12)
CAP = 7 # JP per-row glyph cap value
# --debug probe (gate-design only, never shipped): stores one tuple per row-
# builder call into an EWRAM ring so a scratch run can be ramdumped and read.
# DE18/DFF8 turned out to be the NAME-ENTRY composer objects (pass-155), so the
# shipping scene gate needs a record-side field: this probe dumps the frame.
RING = 0x02030000 # EWRAM ring: idx word, then 512 tuples of 11 u32
RING_STRIDE = 44
RING_COUNT = 512
DBG_OUT = os.path.join(REPO, "work", "qa", "record_hdr_debug.tsv")
DBG_CODE = [
 # sentinels FIRST: prove the cave executed at all (S0 before any frame read,
 # S1 after), so a fault in the frame reads is distinguishable from "cave
 # never ran". EWRAM top, far from the ring and the game's data.
 "movs r0, #0x5A",
 "ldr r1, [pc, #0]", # S0 addr
 "str r0, [r1, #0]",
 "ldr r5, [pc, #0]", # 0: RING base
 "mov r3, r5",
 "ldr r1, [r5, #0]", # ring index
 "lsls r2, r1, #2",
 "lsls r6, r1, #3",
 "adds r2, r6", # *4 + *8
 "lsls r6, r1, #5",
 "adds r2, r6", # *44
 "adds r5, r2",
 "adds r5, #4", # slot = RING + 4 + idx*44
 "str r4, [r5, #0]", # frame ptr
 "ldr r2, [r4, #0]",
 "str r2, [r5, #4]",
 "ldr r2, [r4, #4]",
 "str r2, [r5, #8]",
 "ldr r2, [r4, #8]",
 "str r2, [r5, #12]",
 "ldr r2, [r4, #0xC]",
 "str r2, [r5, #16]",
 "ldr r2, [r4, #0x10]",
 "str r2, [r5, #20]",
 "ldr r2, [r4, #0x14]",
 "str r2, [r5, #24]",
 "ldr r2, [r4, #0x18]",
 "str r2, [r5, #28]",
 "ldr r2, [r4, #0x1C]",
 "str r2, [r5, #32]",
 "ldr r6, [r4, #0x12]", # row descriptor
 "str r6, [r5, #36]",
 "ldr r6, [r6, #0x12]", # glyph cap
 "str r6, [r5, #40]",
 "adds r1, #1",
 "ldr r2, [pc, #0]", # RING_COUNT
 "cmp r1, r2",
 "bhi .wrap",
 ".keep:",
 "str r1, [r3, #0]",
 "ldr r0, [pc, #0]", # S1 addr
 "movs r2, #0xA5",
 "str r2, [r0, #0]",
 "b .ret",
 ".wrap:",
 "movs r1, #0",
 "str r1, [r3, #0]",
 ".ret:",
 "ldr r0, [r4, #4]", # replayed epilogue instructions
 "adds r0, #1",
 "b.w 0x%08X" % SITE_RET, # return without writing lr
]
# pool words bind to placeholders in code order: S0 ldr, RING ldr, COUNT ldr, S1 ldr
DBG_POOL = [0x0203F000, RING, RING_COUNT, 0x0203F004]

ks = Ks(KS_ARCH_ARM, KS_MODE_THUMB)
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
md.detail = False

# Register budget at the site: r4 is live (the replayed ldr r0,[r4,#4] reads
# it); r5-r7 are dead there (the builder's own pops at 0x08025482/0x0802548A
# reload them from its frame), r0-r3 are AAPCS scratch. lr is NOT scratch:
# the builder returns via pop {r1}; bx r1, but lr at the site holds the
# CALLER's return address (the caller ends in bx lr), so a BL here would
# send the caller into the middle of this epilogue and reset the game
# (measured: bl variant crashes to the Konami logo by f5000 on crt_record).
# The gate and the cave return therefore use 4-byte B.W branches, which
# write no register at all. The cave needs NO push/pop; only r4 survives.
CODE = [
    "ldr r0, [pc, #0]",      # 0: DE18
    "ldr r0, [r0]",
    "ldr r1, [pc, #0]",      # 1: record row-0 script ROM ptr
    "cmp r0, r1",
    "bne .skip",
    "ldr r5, [pc, #0]",      # 2: row buffer
    "movs r6, #0",
    ".n1:",
    "ldrb r0, [r5, r6]",
    "cmp r0, #0",
    "beq .n2",
    "adds r6, #1",
    "cmp r6, #64",
    "bcc .n1",
    ".n2:",
    "ldr r7, [pc, #0]",      # 3: name buffer
    "movs r1, #0",
    ".k1:",
    "ldrb r0, [r7, r1]",
    "cmp r0, #0",
    "beq .k2",
    "adds r1, #1",
    "cmp r1, #16",
    "bcc .k1",
    ".k2:",
    "cmp r1, #0",
    "beq .cap",
    "movs r2, r1",           # hold the name length (r1 is reused in .cp)
    "ldrb r0, [r5, r6]",     # idempotence: seg1 already ends 0x20 + name[0]?
    "cmp r0, #0x20",
    "bne .ap",
    "adds r0, r5, r6",
    "ldrb r2, [r0, #1]",
    "ldrb r0, [r7]",
    "cmp r2, r0",
    "beq .cap",
    ".ap:",
    "movs r0, #0x20",
    "strb r0, [r5, r6]",
    "adds r6, #1",
    "movs r3, #0",
    ".cp:",
    "ldrb r1, [r7, r3]",
    "strb r1, [r5, r6]",
    "adds r3, #1",
    "adds r6, #1",
    "cmp r3, r2",
    "bcc .cp",
    "movs r1, #0",
    "strb r1, [r5, r6]",
    ".cap:",
    "ldr r0, [pc, #0]",      # 4: row-0 descriptor
    "movs r1, #%d" % CAP,
    "strb r1, [r0, #0x12]",
    ".skip:",
    "ldr r0, [r4, #4]",      # replayed epilogue instructions
    "adds r0, #1",
    "b.w 0x%08X" % SITE_RET,  # return without writing lr
]
POOL = [DE18, ROW0_SCRIPT_ROM, ROW_BUF, NAME_BUF, ROW0_DESC]


def asm(src, addr=0):
    enc, _ = ks.asm(src, addr=addr)
    return bytes(enc)


def thumb_bw(pc, target):
    """4-byte B.W from the assembler: no register written (lr-safe)."""
    enc = asm("b.w 0x%08X" % target, pc)
    assert len(enc) == 4, "b.w encoded %d bytes" % len(enc)
    return enc


def build_cave(src_lines, pool, base):
    """Two-pass assemble: pass 1 sizes the code (whole source, so keystone can
    resolve local labels); pass 2 encodes each [pc, #imm] literal load by hand
    with the house aligned-PC semantics (build_beg_oam_hook.py patch_ldr):
    delta = pool_word - ((ldr_addr + 4) & ~3), imm8 = delta // 4."""
    src = "\n".join(src_lines)
    code = asm(src, base)
    assert len(code) % 2 == 0
    pool_start = (len(code) + 3) & ~3          # 4-aligned pool after code
    n_slot = src.count("pc, #0")
    assert n_slot == len(pool), "pool placeholders %d != %d" % (n_slot, len(pool))
    # pass 2: patch the placeholder ldr-literal halfwords in the assembled
    # stream. Walk decoded instructions, not source lines: keystone may widen
    # some ops to 32-bit forms (adds.w, ldr.w), so source lines are not 1:1
    # with halfwords.
    n_half = len(code) // 2
    halfwords = list(struct.unpack("<%dH" % n_half, code))
    slot = 0
    addr = base
    for ins in md.disasm(code, base):
        mem = ins.op_str.split(",", 1)[1].lstrip() if "," in ins.op_str else ""
        if ins.mnemonic == "ldr" and mem.startswith("[pc, #0"):
            rt = int(ins.op_str.split(",")[0][1:])
            pool_addr = base + pool_start + slot * 4
            delta = pool_addr - ((addr + 4) & ~3)
            assert 0 <= delta <= 255 * 4 and delta % 4 == 0, "pool delta %d @ %#x" % (delta, addr)
            hw = (addr - base) // 2
            assert halfwords[hw] >> 11 == 0b01001, "slot %d is not ldr-literal" % slot
            halfwords[hw] = 0x4800 | (rt << 8) | (delta >> 2)
            slot += 1
        addr += ins.size
    assert slot == len(pool)
    out = struct.pack("<%dH" % n_half, *halfwords)
    out += b"\x00\x00" * ((pool_start - len(code)) // 2)
    out += b"".join(struct.pack("<I", w) for w in pool)
    assert len(out) == pool_start + 4 * len(pool)
    return bytes(out), len(code)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--debug", action="store_true",
                    help="emit the EWRAM ring probe cave (gate design) to "
                    "work/qa/record_hdr_debug.tsv instead of the shipping "
                    "stage TSV; scratch-patch only, never wired into build.py")
    args = ap.parse_args()
    rom = bytearray(open(BASE, "rb").read())
    site_off = SITE - 0x08000000
    assert bytes(rom[site_off:site_off + len(SITE_OLD)]) == SITE_OLD, "site bytes drifted"
    src_lines, pool = (DBG_CODE, DBG_POOL) if args.debug else (CODE, POOL)
    out_path = DBG_OUT if args.debug else OUT
    cave, code_len = build_cave(src_lines, pool, CAVE)
    cave_off = CAVE - 0x08000000
    assert all(b == 0 for b in rom[cave_off:cave_off + len(cave)]), "cave space not free"

    gate = thumb_bw(SITE, CAVE)
    # decode checks: gate is one B.W (never BL: lr holds the caller's return
    # address), cave code is Thumb-1 throughout and returns by B.W
    ins = list(md.disasm(gate, SITE))
    assert len(ins) == 1 and ins[0].mnemonic != "bl", ins
    assert int(ins[0].op_str.replace("#", ""), 16) == CAVE, ins[0]
    code_ins = list(md.disasm(cave[:code_len], CAVE))
    assert sum(i.size for i in code_ins) == code_len, "cave code has an undecodable half"
    assert code_ins[-1].mnemonic in ("b", "b.w"), code_ins[-1]
    assert int(code_ins[-1].op_str.replace("#", ""), 16) == SITE_RET, code_ins[-1]

    rows = [
        (site_off, SITE_OLD.hex(), gate.hex()),
        (cave_off, "00" * len(cave), cave.hex()),
    ]
    header = (
        "# pass-209 record-header Name-row hook: re-append the saved name after\n"
        "# seg1's NUL and force the row-0 glyph cap to 7 at the row builder's\n"
        "# epilogue (0x08025478). Gate: record scene only (DE18[0] == 0x082CF1DC).\n"
    ) if not args.debug else (
        "# record_hdr_debug: gate-design probe cave (EWRAM ring at 0x02030000),\n"
        "# scratch-patch only (tools/applypoke.py), never wired into build.py.\n"
    )
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(header +
                "# 3-column form for build.py apply_tsv: DECIMAL rom_offset, old_hex, new_hex.\n"
                "# Old bytes verified byte-exact against rom/Hikaru no Go (Japan).gba.\n")
        for off, old, new in rows:
            f.write("%d\t%s\t%s\n" % (off, old, new))
    print("wrote %s: gate %d bytes @ %#x, cave %d bytes @ %#x" %
          (out_path, len(gate), SITE, len(cave), CAVE))


if __name__ == "__main__":
    main()
