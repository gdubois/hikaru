#!/usr/bin/env python3
"""U2: dialog/name-band speaker name draws full-width; make the name bytes half-width.

Defect (docs/passes/open-bugs.md U2, build/name_render.ss0): the sentence-start
speaker name in the dialog box renders with full-width wide-pitch glyphs ("B o b b")
while the body text is half-width narrow. Measured cause: the name-entry grid
handler stores each typed char into the keypad copy 0x0200B154 as a custom
full-width pair (lead 0x82 + trail = the ASCII code, e.g. 'B' -> 82 42), and every
downstream reader (band push copy at 0x0200DFF8, the dialog line staging, the
record header) inherits those pairs; the dialog printer classifies any lead
>= 0x81 as a full-width glyph at 2-cell pitch (pass-149 tables), so the name
lands wide while half-width ASCII body text lands narrow.

Fix: hook the handler's pair store (0x0801AD72 `strb r0,[r2]` /
`strb r1,[r2,#1]`, the writer pinned by watchpoint at f4841 on the r4 route,
work/gfx/p184) with a free-space cave that converts the custom pair to a single
half-width ASCII byte. Re-gated from live evidence (handler disasm at
0x0801AD68 + the pass-184 watchpoint), not the falsified lsls/lsrs lead
extraction: lead = r0&0xFF (r0 = r1>>8, the handler's unhooked lsrs) and
trail = r1&0xFF; on lead 0x82 with trail in 0x20..0x7E the cave stores the
trail byte at [r2] and zeroes [r2,#1] (the stride-2 slot stays NUL-clean for
the handler's own stride-2 terminators); every other pair (real SJIS, filler
81 40) falls through to the site's original two stores byte-exact. Stride-2
indexing, the cap counter and the NUL position are preserved, so measure/cap
logic is unchanged; only the stored encoding changes. The cave is 16-bit-only
by necessity: the GBA CPU is ARM7TDMI (ARMv4T) with no T32 (32-bit Thumb)
support, so a 32-bit AND-immediate mask (`ands r3, rX, #0xff`) is misdecoded
as two 16-bit garbage ops and the gate falls to miss even for in-range pairs
(proven by the pass-187 mGBA watchpoint matrix); the lead/trail masks
therefore use 16-bit lsls #24 / lsrs #24. The 32-bit bl at the site decodes
fine in mGBA.

Emits work/namewidth_hook.tsv (3-column apply_tsv form). The stage was dropped
from build.py's GFX_STAGES (pass-185 verdict: U2 pin unresolved); the TSV
stays a measurement artifact for tests/test_name_width_hook.py, outside
patches/ so the stage-shape gate keeps meaning "every stage ships".
"""
import os
import struct
import sys

from keystone import *
from capstone import *

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(ROOT, ".."))

SITE = 0x0801AD72              # handler pair store: strb r0,[r2]; strb r1,[r2,#1]
SITE_OLD = bytes.fromhex("10 70 51 70 00 21".replace(" ", ""))
SITE_LEN = 6                   # two stores (4B) + movs r1,#0 (2B, moved into cave)
CAVE = 0x08070938              # zero free run 0x08070937..0x08070A3A on base
BASE = os.path.join(REPO, "rom", "Hikaru no Go (Japan).gba")

FW_LEAD = 0x82                 # custom full-width lead the grid handler writes
TRAIL_LO, TRAIL_HI = 0x20, 0x7E  # printable ASCII trail range

ks = Ks(KS_ARCH_ARM, KS_MODE_THUMB)
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)

# Live evidence (pass-184 watchpoint + handler disasm at 0x0801AD68, and the
# pass-187 mGBA watchpoint matrix): the handler computes r0 = r1>>8 (lsrs at
# 0x0801AD70, left unhooked), r1 is the pair word (lead in byte 1, trail in
# byte 0, ldrsb sign-extension garbage above), r2 is the slot address. The
# cave MUST be 16-bit-only: the GBA CPU is ARM7TDMI (ARMv4T), which has no T32
# (32-bit Thumb) support, so a 32-bit `ands r3, rX, #0xff` is misdecoded as two
# 16-bit garbage ops and the gate falls to miss even for in-range pairs (the
# pass-187 diag runs proved this). The lead/trail masks therefore use 16-bit
# lsls #24 / lsrs #24 (r3 = rX & 0xff); the 32-bit bl at the site decodes fine
# in mGBA. The handler's movs r1,#0 (replaced by the site's nop pad) is
# re-executed in the cave.
SRC = """
push {r3, lr}
lsls r3, r0, #24
lsrs r3, r3, #24
cmp r3, #0x82
bne miss
lsls r3, r1, #24
lsrs r3, r3, #24
cmp r3, #0x20
bmi miss
cmp r3, #0x7E
bhi miss
strb r3, [r2]
movs r3, #0
strb r3, [r2, #1]
b done
miss:
strb r0, [r2]
strb r1, [r2, #1]
done:
movs r1, #0
pop {r3, pc}
"""


def fw_latin_pair(word):
    """Custom full-width pair word -> ASCII byte, or None to keep the pair."""
    if (word >> 8) & 0xFF != FW_LEAD:
        return None
    trail = word & 0xFF
    if TRAIL_LO <= trail <= TRAIL_HI:
        return trail
    return None


def main():
    rom = open(BASE, "rb").read()
    assert rom[SITE - 0x08000000:SITE - 0x08000000 + SITE_LEN] == SITE_OLD, \
        f"site bytes drifted at {SITE:#x}"
    blob = bytearray(ks.asm(SRC, addr=CAVE)[0])
    free = rom[CAVE - 0x08000000:CAVE - 0x08000000 + len(blob)]
    assert free == bytes(len(blob)), f"cave region not zero on base at {CAVE:#x}"

    bl = bytes(ks.asm(f"bl {CAVE:#x}", addr=SITE)[0])
    assert len(bl) == 4, f"bl not 32-bit: {bl.hex(' ')}"
    for i in md.disasm(bl, SITE):
        assert i.mnemonic == "bl" and i.op_str.lstrip("#") == f"{CAVE:#x}", i.op_str
    new = bl + bytes.fromhex("c046")          # nop fills the moved movs r1,#0 slot

    print(f"cave @ {CAVE:#x} ({len(blob)} bytes); site {SITE:#x}: "
          f"{SITE_OLD.hex(' ')} -> {new.hex(' ')}")
    for i in md.disasm(bytes(blob), CAVE):
        print(f"  {i.address:08x}  {i.bytes.hex(' '):<16} {i.mnemonic} {i.op_str}")

    tsv = os.path.join(REPO, "work", "namewidth_hook.tsv")
    os.makedirs(os.path.dirname(tsv), exist_ok=True)
    with open(tsv, "w", encoding="utf-8", newline="\n") as f:
        f.write("# U2 name-width hook (pass-184 site, re-gated from live watchpoint\n"
                "# + handler-disasm evidence): the name-entry grid handler's full-width\n"
                "# pair store at 0x0801AD72 (strb r0,[r2] / strb r1,[r2,#1] / movs r1,#0)\n"
                "# becomes a bl to the free-space cave at 0x08070938. The cave is\n"
                "# 16-bit-only (ARM7TDMI has no T32): the masks use lsls #24/lsrs #24,\n"
                "# not a 32-bit AND-immediate, which the CPU misdecodes. The cave gates on\n"
                "# lead = r0&0xFF (r0 = r1>>8, the handler's unhooked lsrs) and trail =\n"
                "# r1&0xFF; on a custom fw-Latin pair (lead 0x82, trail 0x20..0x7E) it\n"
                "# stores ONE half-width ASCII byte (the trail) at [r2] and zeroes [r2,#1]\n"
                "# (stride-2 slot kept NUL-clean); every other pair (real SJIS, filler\n"
                "# 81 40) replays the site's original two stores byte-exact. The handler's\n"
                "# movs r1,#0 is re-executed in the cave. Stride-2 indexing and the\n"
                "# cap/NUL logic are unchanged. 3-column apply_tsv form.\n")
        f.write(f"{SITE - 0x08000000}\t{SITE_OLD.hex()}\t{new.hex()}\n")
        f.write(f"{CAVE - 0x08000000}\t{'00' * len(blob)}\t{blob.hex()}\n")
    print(f"wrote {tsv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
