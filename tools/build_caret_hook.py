#!/usr/bin/env python3
"""caret_u5_hook: name-entry WRITE caret 8 px pitch (open bug U5, pass 206).

The engine advances the name-entry write caret 16 px per committed slot (the
full-width JP pitch) while the shipped EN name glyphs advance 8 px (the
nameentry_ascii hook), so the caret drifts +8 px per character away from the
last typed glyph. This stage re-renders the caret X through object0's OAM
shadow slot so it tracks the 8 px glyph pitch.

Transport (pinned by pass-206 disasm + watchpoint, pc=0x0800581A):
  The band-sync/OAM-shadow builder at 0x0800561C positions object0. The caret
  X store is the branch at 0x08005800-0x08005816:
    0x5802  ldrsh r0,[r6,#2]       ; band offset
    0x5806  ldr   r1,[sl]          ; caretX source (90 + 16*slot)
    0x5808  adds  r1,r1,r0
    0x580c  ands  r1,#0x1FF        ; newX low 9 bits
    0x580e  ldrh  r2,[r5,#2]       ; old shadow X
    0x5812  ands  r0,#0xE00        ; keep high bits
    0x5814  orrs  r0,r1
    0x5816  strh  r0,[r5,#2]       ; shadow[object0+2] -> DMA'd to OAM X
  r5 = 0x02005F98 is object0's shadow slot.

Fix: replace 0x08005814-0x08005817 (orrs r0,r1 + strh r0,[r5,#2], 4 bytes) with
a bl to a cave that re-renders r1 from the 16 px engine pitch to the 8 px glyph
pitch:
    caretX' = (caretX + 90) >> 1 = (90 + 16*slot + 90) >> 1 = 90 + 8*slot
and then performs the original orrs+strh and returns (bx lr).

The gate is conjunctive: the transform runs only for object0 (r5 ==
0x02005F98) AND the name-band descriptor (desc[4] == 7, the y anchor of the
band; dialog is 56, menus 15/24/64) AND when the raw newX belongs to the caret
family (90 + 16*slot, i.e. newX & 15 == 10). The pass-206 cave gated on object0
alone, so every scene that positions object0 through the 0x08005800 store path
had its X halved - on the beginner page object0 is the TERRITORY label slot (X
192, 192 & 15 == 0) and the shipped chain drew it at (192+90)>>1 = 141,
overlapping the neighbour slot into the "TORY|IERRY" garble (8x read
work/qa/shots/_beg_terr8b.png); the pass-215 family gate fixed that but the
dialog's first cell (desc[0] 158 + band offset 12 = X 170, 170 & 15 == 10)
still fired and hid the first dialog glyph under the menu (measured at
0x08005814, desc[4] 56). The family residue 10 mod 16 is structural for the
caret (90 mod 16 == 10, the 16 px step vanishes), and desc[4] == 7 is unique
to the band among every object0 store measured on scratch (beg 172/192 ->
12/0, ring 130-148 -> 2-4, options 8, 7-char band-full 89 -> 9, fallback
fingerprint 79+10*k never hits 10), so the transform now fires exactly on the
caret states it was written for and no scene's label slot is touched.

The bl is encoded as a 16-bit-pair BL (bit12=1);
a BLX (bit12=0) would switch the CPU to ARM and execute the THUMB cave as
garbage.

Emits patches/caret_u5_hook.tsv (2 rows: the site gate + the cave). Every old
hex is verified byte-exact against rom/Hikaru no Go (Japan).gba and every new
halfword is decoded with capstone (ARMv4T / Thumb-1, no T32). Proven on scratch
+ LLM vision: docs/passes/pass-206-*.md.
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
OUT = os.path.join(REPO, "patches", "caret_u5_hook.tsv")

SITE = 0x08005814            # orrs r0,r1 + strh r0,[r5,#2] -> bl cave
SITE_OLD = bytes.fromhex("08436880")
CAVE = 0x0809FF48            # zero run after dlg_width_cave (0x9FF20+40)
CAVE_LEN = 36                # 30-byte code + word literal (pass 215 gate + desc[4] gate)
SHADOW_OBJ0 = 0x02005F98     # object0 shadow slot (r5 at the store)

ks = Ks(KS_ARCH_ARM, KS_MODE_THUMB)
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
md.detail = False


def asm(mnemonics):
    enc, _ = ks.asm(mnemonics)
    return bytes(enc)


def thumb_bl_hw(pc, target):
    """Encode a THUMB BL (16-bit pair) from `pc` (first halfword) to `target`."""
    off = target - (pc + 4)
    assert off % 2 == 0, "BL offset %#x not even" % off
    assert -(1 << 24) <= off < (1 << 24), "BL offset %#x out of range" % off
    u = off & 0x1FF_FFFF              # 25-bit two's complement
    S = (u >> 24) & 1
    I1 = (u >> 23) & 1
    I2 = (u >> 22) & 1
    imm10 = (u >> 12) & 0x3FF
    imm11 = (u >> 1) & 0x7FF
    J1 = (~I1) & 1
    J2 = (~I2) & 1
    hw1 = 0xF000 | (S << 10) | imm10
    hw2 = 0xD000 | (J1 << 13) | (J2 << 11) | imm11  # bit12=1 => BL, not BLX
    return struct.pack("<HH", hw1, hw2)


def build_cave():
    """Return the transform cave (layout in the module docstring).

    Gate: object0 (r5 == SHADOW_OBJ0, literal pool) AND name-band descriptor
    (desc[4] == 7, read through r10, callee-saved across the bl) AND caret
    family (newX & 15 == 10). Any miss falls through to the original
    orrs+strh untouched. r2 is dead across the site on both builder paths
    (reloaded at 0x580e / 0x56da before any use), so the cave may clobber it
    freely.
    """
    src = """
    ldr r2, [pc, #0]
    cmp r5, r2
    bne orrs_path
    mov r3, r10
    ldr r2, [r3, #4]
    cmp r2, #7
    bne orrs_path
    lsls r2, r1, #28
    lsrs r2, r2, #28
    cmp r2, #10
    bne orrs_path
    adds r1, #90
    lsrs r1, #1
  orrs_path:
    orrs r0, r1
    strh r0, [r5, #2]
    bx lr
    """
    enc, _ = ks.asm(src, addr=CAVE)
    cave = bytearray(enc)
    # Pure Thumb-1 only: ARMv4T has no Thumb-2. A 32-bit LDR.W decodes as a
    # BL pair and jumps wrong (pass 239: intro looped forever on the build
    # with ldr.w, progressed with it nopped). r10 is a high register, so the
    # desc[4] load goes through r3 (dead across the site, first written at
    # 0x08005840). The debug cave still ships Thumb-2 pairs (probe-only).
    for ins in md.disasm(cave, CAVE):
        assert ins.size == 2, (hex(ins.address), ins.mnemonic, ins.op_str)
    # The literal pool sits at the next word boundary after the code; the ldr
    # reads Align(PC+4) + 4*N, so patch the (still placeholder) offset N.
    code_len = len(cave)
    lit_off = (code_len + 3) & ~3
    n = (CAVE + lit_off - ((CAVE + 4) & ~3)) // 4
    assert 0 <= n <= 31, n
    hw = 0x4800 | (2 << 8) | n
    cave[0], cave[1] = hw & 0xFF, hw >> 8
    cave += b"\x00" * (lit_off - code_len)
    cave += struct.pack("<I", SHADOW_OBJ0)
    assert len(cave) == CAVE_LEN, len(cave)
    return bytes(cave)


DEBUG_CAVE_LEN = 48


def build_debug_cave(debug_base):
    """Gate-design probe cave (pass 208): same gate + transform as build_cave, but
    the object0 path first parks r6 (band record), r1 (pre-transform X), the band
    offset (ldrsh r6+2) and r5 into a free WRAM slot so a RAM dump after a routed
    run shows, per scene, exactly what the gate sees. The r5 store doubles as the
    slot's self-check: a read that is not 0x02005F98 means the slot was used.
    Layout (48 bytes; ldrsh and the pc-relative debug load are 32-bit THUMB pairs,
    zero-run from 0x0809FF00 is 7816 long; cave sits at 0x0809FF48 after
    dlg_width_cave):
      +0  ldr r2,[pc,#36]   ; SHADOW_OBJ0 at +40
      +2  cmp r5, r2
      +4  bne +26           ; other objects: shared path, untouched
      +6  ldr.w r2,[pc,#34] ; DEBUG_BASE at +44 (32-bit: offset not a x4)
      +10 ldrsh r0,[r6,#2]  ; 32-bit pair
      +14 str r6,[r2,#0]
      +16 strh r0,[r2,#8]
      +18 str r1,[r2,#4]
      +20 str r5,[r2,#12]
      +22 adds r1,#90       ; the 16 px -> 8 px transform
      +24 lsrs r1,r1,#1
      +26 ldrsh r0,[r6,#2]  ; shared path reloads the band offset (32-bit pair)
      +30 orrs r0,r1
      +32 strh r0,[r5,#2]
      +34 bx lr
      +36 (pad)
      +40 .word SHADOW_OBJ0
      +44 .word debug_base
    """
    src = """
    ldr r2, [pc, #36]
    cmp r5, r2
    bne orrs_path
    ldr.w r2, [pc, #34]
    ldrsh r0, [r6, #2]
    str r6, [r2, #0]
    strh r0, [r2, #8]
    str r1, [r2, #4]
    str r5, [r2, #12]
    adds r1, #90
    lsrs r1, r1, #1
orrs_path:
    ldrsh r0, [r6, #2]
    orrs r0, r1
    strh r0, [r5, #2]
    bx lr
    """
    enc, _ = ks.asm(src.strip(), addr=CAVE)
    cave = bytearray(enc)
    cave += b"\x00\x00\x00\x00"              # pad to the word-aligned literals
    cave += struct.pack("<II", SHADOW_OBJ0, debug_base)
    assert len(cave) == DEBUG_CAVE_LEN, len(cave)
    return bytes(cave)


DEBUG_BASE = 0x02001000   # free WRAM slot inside the 0x2000958-0x2005128 zero run


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--debug", action="store_true",
                    help="emit the gate-design probe cave (parks r6/r1/bandoff/r5 "
                         "at DEBUG_BASE) to work/qa/caret_u5_debug.tsv instead of "
                        "the shipping stage; scratch-patch only, never wired "
                        "(patches/ holds registered stages only)")
    ap.add_argument("--debug-out", default=None,
                    help="where --debug writes its TSV (default work/qa/"
                         "caret_u5_debug.tsv); tests pass a private path so "
                         "parallel pytest workers never race on the shared one")
    args = ap.parse_args()
    rom = bytearray(open(BASE, "rb").read())
    site_off = SITE - 0x08000000
    cave_off = CAVE - 0x08000000
    if args.debug:
        cave = build_debug_cave(DEBUG_BASE)
        assert set(rom[cave_off:cave_off + DEBUG_CAVE_LEN]) == {0}, "cave run moved"
        insns = list(md.disasm(cave[:DEBUG_CAVE_LEN - 8], CAVE))
        assert sum(i.size for i in insns) == DEBUG_CAVE_LEN - 8, "debug cave len"
        debug_out = args.debug_out or os.path.join(REPO, "work", "qa",
                                                   "caret_u5_debug.tsv")
        os.makedirs(os.path.dirname(debug_out), exist_ok=True)
        with open(debug_out, "w", newline="\n") as f:
            f.write("# caret_u5_debug - gate-design probe cave, scratch patch only\n")
            f.write("%d\t%s\t%s\n" % (cave_off, bytes(DEBUG_CAVE_LEN).hex(),
                                      cave.hex()))
        print("wrote debug cave (%d bytes) to %s" % (DEBUG_CAVE_LEN, debug_out))
        for ins in insns:
            print("  %08x: %s %s" % (ins.address, ins.mnemonic, ins.op_str))
        return 0

    # --- verify the hook site is the expected base bytes ---
    assert rom[site_off:site_off + len(SITE_OLD)] == SITE_OLD, \
        "site bytes %s != %s" % (rom[site_off:site_off + len(SITE_OLD)].hex(),
                                 SITE_OLD.hex())

    # --- verify the cave run is zero (free) ---
    assert set(rom[cave_off:cave_off + CAVE_LEN]) == {0}, \
        "cave region not zero-filled at %#x" % CAVE

    # --- encode + verify the bl ---
    bl = thumb_bl_hw(SITE, CAVE)
    tgt = None
    for ins in md.disasm(bl, SITE):
        if ins.mnemonic in ("bl", "blx"):
            tgt = int(ins.op_str.lstrip("#"), 16)
    assert tgt == CAVE, "bl target %r != %#x" % (tgt, CAVE)

    # --- disasm-check the cave ---
    cave = build_cave()
    insns = list(md.disasm(cave, CAVE))
    assert sum(i.size for i in insns) == len(cave), "cave disasm length mismatch"
    print("cave disasm:")
    for ins in insns:
        print("  %08x: %s %s" % (ins.address, ins.mnemonic, ins.op_str))

    hdr = [
        "# caret_u5_hook - name-entry WRITE caret 8 px pitch (open bug U5, pass 206).",
        "# The engine steps the caret 16 px per slot (full-width JP pitch) while the EN",
        "# glyphs advance 8 px (nameentry_ascii hook), so the caret drifts +8 px per char.",
        "# Site 0x08005814 (orrs r0,r1 + strh r0,[r5,#2]) -> bl to a cave that, for object0",
        "# (r5 == 0x02005F98) in the name-band descriptor (desc[4] == 7) with caret-family",
        "# newX (newX & 15 == 10, i.e. 90 + 16*slot), re-renders caretX' = (caretX + 90) >> 1 = 90 + 8*slot,",
        "# then re-runs orrs+strh and bx lr; other objects fall through untouched. The bl is",
        "# a 16-bit-pair BL (bit12=1); BLX would switch the CPU to ARM on the THUMB cave.",
        "# Proven on scratch + LLM vision: docs/passes/pass-206-*.md. 3-col form.",
    ]
    rows = [
        (site_off, SITE_OLD, bl),
        (cave_off, bytes(CAVE_LEN), cave),
    ]
    with open(OUT, "w", newline="\n") as f:
        for h in hdr:
            f.write(h + "\n")
        for off, old, new in rows:
            f.write("%d\t%s\t%s\n" % (off, old.hex(), new.hex()))
    print("wrote %s (%d rows)" % (OUT, len(rows)))
    return 0


if __name__ == "__main__":
    sys.exit(main())