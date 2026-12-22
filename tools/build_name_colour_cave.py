#!/usr/bin/env python3
"""Assemble patches/name_colour_cave_hook.tsv: the player-name token
(87 40) draws in mode 0, like body text, not in the speaker-run
colour (pass 243). Two dialog renderers handle the token:

- 0x08026DC0: expands the name via 0x08017D8C at 0x08026E32, then
  copies it out stamping each glyph pair with the mode byte at
  [sp+0x34]. Cave 0x0809FF6C hooks the expander call and zeroes the
  caller's mode byte after it returns.
- 0x080276xx: decodes 87 40 as pair word 0x8740 and looks it up with
  `movs r1, #0; bl 0x08028bc0` at 0x08027764, blitting with the mode
  at [r5+0x20]. Cave 0x0809FF80 hooks that lookup: for pair 0x8740
  only it saves the mode, zeroes it for the blit, then restores it.
"""
from keystone import Ks, KS_ARCH_ARM, KS_MODE_THUMB

ks = Ks(KS_ARCH_ARM, KS_MODE_THUMB)

# --- expander cave (0x08026E32 -> 0x0809FF6C) ---
# push {lr} first: the inner BL overwrites lr, and bx lr would loop
# forever. push is one word, so cave sp is caller_sp - 4 and
# [sp+0x38] is the caller's [sp+0x34] mode slot. pop {pc} returns.
EXP_CAVE, EXP_SITE = 0x0809FF6C, 0x08026E32
exp_src = """
push {lr}
bl 0x08017d8c
movs r1, #0
str r1, [sp, #0x38]
pop {pc}
"""
enc, _ = ks.asm(exp_src, addr=EXP_CAVE)
exp_cave = bytes(enc)
assert len(exp_cave) == 12, len(exp_cave)
exp_new, _ = ks.asm("bl 0x%08x" % EXP_CAVE, addr=EXP_SITE)
exp_new_hex = bytes(exp_new).hex()

# --- draw-loop cave (0x08027FD6 -> 0x0809FF90) ---
# The story-dialog draw loop (0x08027Fxx) dispatches the 0x87-prefixed
# markers: 0x54 -> mode 0, 0x55 -> mode 1 (speaker cyan), 0x56 -> mode 2,
# all stamped into [sp+0x614]. The name token 87 40 falls through to the
# glyph expansion at 0x08027FE8 and inherits the speaker mode. The cave
# hooks the 0x56 fallthrough (bne + movs r1, #2 -> bl), forces mode 0
# for 0x40, and re-does the 0x56 case. r0/r2 are dead at the fallthrough;
# all far jumps are unconditional B.W (conditional wide branches encode
# badly here).
DRAW_CAVE, DRAW_SITE = 0x0809FFB0, 0x08027FD6
draw_src = """
cmp r0, #0x40
bne check56
ldr r2, =0x614
add r2, sp, r2
movs r0, #0
str r0, [r2]
b 0x08027FE8
check56:
cmp r0, #0x56
beq set56
b 0x08027FE8
set56:
movs r1, #2
b 0x08027FDA
"""
enc, _ = ks.asm(draw_src, addr=DRAW_CAVE)
draw_cave = bytes(enc)
assert len(draw_cave) == 36, len(draw_cave)
assert draw_cave[-4:] == (0x614).to_bytes(4, "little"), draw_cave.hex()
draw_new, _ = ks.asm("bl 0x%08x" % DRAW_CAVE, addr=DRAW_SITE)
draw_new_hex = bytes(draw_new).hex()
assert len(draw_new_hex) // 2 == 4, draw_new_hex

# --- renderer cave (0x08027764 -> 0x0809FF80) ---
REN_CAVE, REN_SITE = 0x0809FF80, 0x08027764
ren_src = """
ldr r1, =0x8740
cmp r0, r1
bne normal
ldr r2, [r5, #0x20]
push {r2}
movs r1, #0
str r1, [r5, #0x20]
bl 0x08028bc0
pop {r2}
str r2, [r5, #0x20]
bx lr
normal:
movs r1, #0
bl 0x08028bc0
bx lr
"""
enc, _ = ks.asm(ren_src, addr=REN_CAVE)
ren_cave = bytes(enc)
assert len(ren_cave) >= 32 and ren_cave[-4:] == (0x8740).to_bytes(4, "little"), len(ren_cave)
ren_new, _ = ks.asm("bl 0x%08x\nnop" % REN_CAVE, addr=REN_SITE)
ren_new_hex = bytes(ren_new).hex()
assert len(ren_new_hex) // 2 == 6, ren_new_hex

with open("patches/name_colour_cave_hook.tsv", "w", encoding="utf-8") as f:
    f.write("# name_colour_cave_hook: player name (87 40) draws in mode 0.\n")
    f.write("# expander path: 0x08026E32 bl 0x08017D8C -> bl cave 0x0809FF6C,\n")
    f.write("# which calls the expander and zeroes the caller's [sp+0x34]\n")
    f.write("# speaker-mode byte, so the expanded name copies out white.\n")
    f.write("# renderer path: 0x08027764 movs r1,#0; bl 0x08028bc0 -> bl cave\n")
    f.write("# 0x0809FF80; nop. The cave forces [r5+0x20] to 0 around the\n")
    f.write("# font lookup for pair 0x8740 only, restoring it after.\n")
    f.write("# draw-loop path: 0x08027FD6 bne+movs -> bl cave 0x0809FFB0,\n")
    f.write("# which zeroes the draw loop's mode slot [sp+0x614] for the\n")
    f.write("# 87 40 token (the story-dialog draw loop) and re-does 0x56.\n")
    f.write("# 3-column apply_tsv form: DECIMAL offset, old, new.\n")
    f.write("%d\t%s\t%s\n" % (EXP_SITE - 0x08000000, "f0f7abff", exp_new_hex))
    f.write("%d\t%s\t%s\n" % (EXP_CAVE - 0x08000000, "00" * len(exp_cave), exp_cave.hex()))
    f.write("%d\t%s\t%s\n" % (REN_SITE - 0x08000000, "002101f02bfa", ren_new_hex))
    f.write("%d\t%s\t%s\n" % (REN_CAVE - 0x08000000, "00" * len(ren_cave), ren_cave.hex()))
    f.write("%d\t%s\t%s\n" % (DRAW_SITE - 0x08000000, "07d10221", draw_new_hex))
    f.write("%d\t%s\t%s\n" % (DRAW_CAVE - 0x08000000, "00" * len(draw_cave), draw_cave.hex()))
print("expander cave %d bytes, renderer cave %d bytes, draw-loop cave %d bytes"
      % (len(exp_cave), len(ren_cave), len(draw_cave)))
