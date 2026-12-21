#!/usr/bin/env python3
"""nameentry_reorder_hook: seed the name-entry band with the saved name
AND pad the seeded buffer to the full 16-byte (8-pair) field before the
creator measures it.

Root cause (pass 235 continuation): the original trampoline copied the
saved name (B154, packed) into row-0 BUF (0x0200DFF8) and tail-jumped
the creator, which measures BUF and caches the slot count for the row.
With a 1-char seed the measure is 1, so the band's per-commit redraw
(composer 0x08025494 -> dirty flag -> flush plot) clips every later
commit to the first glyph: storage (B154) holds "ABIQ" but the band
shows only "A". Initial entry measures the creation-time filler
(cap 4/7), so its redraw window is full and commits render.

Fix: normalize B154 -> DFF8 as CELLS (glyph, attr) pairs, padded with
0x81 0x40 empty-cell pairs to 8 cells, then NUL-terminate. The creation
measure then counts the full field and commits redraw in a full
window. Empty seed (B154[0] == 0) keeps the original creator path
untouched.

Format (measured at f5450 on HEAD, both saves): B154 may hold either
cell format ('a', 0x00, 0x81, 0x40, ...) from JP-era saves or stride-1
raw glyphs ("ABCD", 0x81, 0x40, ...) written by the EN ascii hook.
Copying raw bytes verbatim into DFF8 pairs ('A','B'), ('C','D') - attr
bit 0x40 set - so every cell renders hidden and the band is empty.
The helper at 468600 discriminates on B154[1] (0x00/0x40 = cell
format, else raw) and expands raw glyphs to (glyph, 0x00).

Run: python3 tools/build_nameentry_reorder.py  (rewrites the TSV)
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "patches", "nameentry_reorder_hook.tsv")

# Cave at ROM 468408 (0x080725B8), 68 bytes of free space, tail-jumps
# the original producer stub at 0x080725FC. r0/r1 (producer args) preserved;
# the ldr must stay at the 4-aligned cave entry - a misaligned literal load
# reads PC+4 unaligned and misses the pool by 2 bytes.
ASM = """
        ldr     r3, =0x0200B154
        push    {r0, r1}
        ldrb    r1, [r3]
        cmp     r1, #0
        beq     .done
        bl      0x08072678
.done:
        pop     {r0, r1}
        b       0x080725FC
"""

# Normalizer helper at ROM 468600 (0x08072678), in the zero run after the
# cap7 trampoline (ends 468596). Reads B154, writes DFF8 as 8 cells + NUL.
HELPER = """
        movs    r3, #1
        lsls    r3, r3, #25
        movs    r0, #0xB1
        lsls    r0, r0, #8
        adds    r0, r0, #0x54
        adds    r3, r3, r0
        movs    r2, #1
        lsls    r2, r2, #25
        movs    r0, #0xDF
        lsls    r0, r0, #8
        adds    r0, r0, #0xF8
        adds    r2, r2, r0
        ldrb    r0, [r3, #1]
        cmp     r0, #0x40
        beq     .cell
        cmp     r0, #0
        beq     .cell
        movs    r1, #0
.raw:
        ldrb    r0, [r3]
        adds    r3, r3, #1
        cmp     r0, #0
        beq     .pad
        cmp     r0, #0x81
        beq     .pad
        cmp     r1, #8
        bhs     .term
        strb    r0, [r2]
        adds    r2, r2, #1
        movs    r0, #0
        strb    r0, [r2]
        adds    r2, r2, #1
        adds    r1, #1
        b       .raw
.cell:
        movs    r1, #0
.cell_loop:
        ldrb    r0, [r3]
        adds    r3, r3, #1
        cmp     r0, #0
        beq     .pad
        cmp     r1, #8
        bhs     .term
        strb    r0, [r2]
        adds    r2, r2, #1
        ldrb    r0, [r3]
        adds    r3, r3, #1
        strb    r0, [r2]
        adds    r2, r2, #1
        adds    r1, #1
        b       .cell_loop
.pad:
        cmp     r1, #8
        bhs     .term
        movs    r0, #0x81
        strb    r0, [r2]
        adds    r2, r2, #1
        movs    r0, #0x40
        strb    r0, [r2]
        adds    r2, r2, #1
        adds    r1, #1
        b       .pad
.term:
        movs    r0, #0
        strb    r0, [r2]
        bx      lr
"""

HEADER = """\
# name-entry reorder trampoline (pass 160, normalized pass 235): the saved-name
# push is reordered ahead of the pad/creator call so creation measures the
# seeded name, normalized B154 -> DFF8 as (glyph, attr) cells padded with
# 0x81 0x40 empty-cell pairs to 8 cells. Without the pad a short seed
# measures short and per-commit redraws clip to the first glyph (band
# shows "A" while storage holds "ABIQ"); raw stride-1 seeds copied
# verbatim pair ('A','B') with attr bit 0x40 set, rendering the whole
# band empty. Hook bl at 0x08025386 (pad/creator) -> bl 0x080725B8
# (cave); the cave calls the normalizer at 0x08072678 and tail-jumps
# the original creator. Proof: docs/passes/pass-160-*.md and pass 235.
"""


def main():
    from keystone import Ks, KS_ARCH_ARM, KS_MODE_THUMB

    ks = Ks(KS_ARCH_ARM, KS_MODE_THUMB)
    enc, _ = ks.asm(ASM, addr=0x080725B8)
    blob = bytes(enc)
    assert len(blob) <= 68, f"cave blob {len(blob)} bytes > 68"
    blob = blob + b"\x00" * (68 - len(blob))

    enc, _ = ks.asm(HELPER, addr=0x08072678)
    helper = bytes(enc)
    assert len(helper) <= 256, f"helper blob {len(helper)} bytes > 256"
    helper = helper + b"\x00" * ((-len(helper)) % 4)

    # Row 1: the hook bl at 0x08025386 (152454), unchanged from pass 160.
    hook, _ = ks.asm("bl 0x080725B8", addr=0x08025386)
    hook = bytes(hook)
    assert len(hook) == 4, hook.hex()

    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(HEADER)
        fh.write(f"152454\t03f04df8\t{hook.hex()}\n")
        fh.write(f"468408\t{'00' * 68}\t{blob.hex()}\n")
        fh.write(f"468600\t{'00' * len(helper)}\t{helper.hex()}\n")
    print("wrote", OUT, "cave", len(blob), "helper", len(helper), "bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
