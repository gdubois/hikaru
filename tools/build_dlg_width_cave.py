#!/usr/bin/env python3
"""Assemble patches/dlg_width_cave_hook.tsv: glyph-count x2 cave for the
confirm-dialog max-width caller (pass 239).

The dialog descriptor builder makes +0x20/2 glyph slots per row, so
+0x20 must be 2 x max glyph count. The shared measure 0x080281F0
returns halfwidth units (ASCII=1), which under-allocates ASCII option
strings ("Yes" -> 2 slots, 's' dropped); the render loop needs that
same halfwidth measure for its break (threshold == byte length), so
the measure itself stays untouched. Only the caller's BL at
0x08022946 is retargeted to a cave counting glyphs x2 via the lead-byte
classifier 0x08028C50.
"""
from keystone import Ks, KS_ARCH_ARM, KS_MODE_THUMB

CAVE = 0x0809FF20

SRC = """
push {r4, r5, lr}
mov r4, r0
movs r5, #0
loop:
ldrb r0, [r4]
cmp r0, #0
beq done
mov r0, r4
bl 0x08028c50
cmp r0, #0
beq single
adds r4, #2
b next
single:
adds r4, #1
next:
adds r5, #2
b loop
done:
mov r0, r5
pop {r4, r5}
pop {r1}
bx r1
"""

ks = Ks(KS_ARCH_ARM, KS_MODE_THUMB)
enc, _ = ks.asm(SRC, addr=CAVE)
cave = bytes(enc)
assert len(cave) % 2 == 0

# Call-site BL at 0x08022946: old -> measure, new -> cave.
old_enc, _ = ks.asm("bl 0x080281f0", addr=0x08022946)
new_enc, _ = ks.asm("bl 0x%08x" % CAVE, addr=0x08022946)
old_bl, new_bl = bytes(old_enc).hex(), bytes(new_enc).hex()

with open("patches/dlg_width_cave_hook.tsv", "w", encoding="utf-8") as f:
    f.write("# dlg_width_cave_hook: confirm-dialog max-width caller counts glyphs x2.\n")
    f.write("# 0x08022946 bl 0x080281F0 (halfwidth measure) -> bl cave 0x0809FF20.\n")
    f.write("# Cave: iterate the string, +2 per glyph (single byte via\n")
    f.write("# 0x08028C50 == 0, else +2 bytes). The shared measure stays\n")
    f.write("# halfwidth: the render loop's break threshold is the byte\n")
    f.write("# length. 3-column apply_tsv form: DECIMAL offset, old, new.\n")
    f.write("%d\t%s\t%s\n" % (0x22946, old_bl, new_bl))
    f.write("%d\t%s\t%s\n" % (CAVE - 0x08000000, "00" * len(cave), cave.hex()))
print("cave %d bytes at %08X, call-site old=%s new=%s" % (len(cave), CAVE, old_bl, new_bl))
