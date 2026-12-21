#!/usr/bin/env python3
"""record_hdr_name_hook: prepend "Name " to the bare name before the
producer measures row 0 (class-A fix, pass 233 continuation).

Root cause: in keyboard flow the dance (0x080725B8, placed by
nameentry_reorder_hook) overwrites row-0 BUF (0x0200DFF8) with the bare
player name before the string producer 0x08028424 measures it, so the
cached glyph count is the name length and the draw clips "Name AA" to
"Na". The named-save flow skips the dance (flag byte 0x0200B154 clear)
and measures the FILL template correctly.

Fix: hook the marker-ext cave's first marker check (0x08072602, `bne`
to the producer call). A non-marker BUF on the row-0 address is the
dance's bare name: shift the 9 dance bytes right by 5, write "Name ",
then call the producer with r2 = 0 (descriptor byte2 for row 0) - the
marker-ext path would pass r2 = [BUF] word, whose bit1 sets the
producer's vertical-plot flag (a first version rendered the string
down the left edge). Other rows keep the original producer call with
r2 intact. r0 (BUF) and r1 (flags struct) are preserved through the
chain. Vision-proven on crt_record + record_details (keyboard flow)
and record_panel (named save, unchanged).

Scene gate (pass 235): the r0 == DFF8 gate alone also fires on the
name-entry band's creation (composer 0x08025386 -> same marker-ext path),
where the trampoline has just written the bare name and the band wants it
bare - prepending "Name " there left the seed field blank (vision-proven,
8-char and 4-char seeds). Cave-entry probes (work/gfx/p235/caveprobe.py)
show the flags struct at r1 is identical in shape but r1[0] = 0x59 on the
name-entry / f4570 fires and 0x0D on the record-panel header fires
(crt_record and record_details alike). The cave now prepends only when
r1[0] == 0x0D; every other fire keeps the original producer call.

Run: python3 tools/build_record_hdr_hook.py  (rewrites the TSV)
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "patches", "record_hdr_name_hook.tsv")

# Band path (pass 235 continuation): the refresh fill (0x08025494) truncates
# the row to the stale creation-time limit, so the producer must measure a
# "Name "-prefixed row here too (else the refresh draw window, which starts
# past the 5 label cells, sees only empty cells). Shift, let the producer
# measure, then restore the 9 bare bytes so the initial draw reads the name
# at offset 0. Stash the bare bytes in row bytes [14..22] (past the shifted
# [0..13]) - never sp or r4-r10: touching sp blacks the scene and the
# producer faithfully preserves clobbered callee-saved registers into the
# composer (both vision-proven, pass 235).
# shift path (pass 237): the dance normalizer writes DFF8 as
# (glyph, attr) cell pairs padded with 0x81 0x40; shifting raw bytes
# left the producer terminating on the first 0x00 attr byte, so only
# the first glyph survived ("Name A" for "AA"). The shift path now
# compacts cell pairs to stride-1 glyphs in place (write pointer never
# passes the read pointer), NUL-terminates, then shifts glyphs +
# terminator right by 5. The band path is unchanged.
ASM = """
bne skip_marker
b 0x08072604
skip_marker:
ldr r3, =0x0200DFF8
cmp r0, r3
bne restore
ldrb r2, [r1]
cmp r2, #0x0D
beq shift
b band
restore:
ldr r2, [r0]
b 0x08072618
shift:
push {r0, r1}
ldr r3, =0x0200DFF8
adds r0, r3, #0
adds r2, r3, #0
compact_loop:
subs r1, r0, r3
cmp r1, #8
bhs term_done
subs r1, r2, r3
cmp r1, #16
bhs term_done
ldrb r1, [r2]
cmp r1, #0
beq term_done
cmp r1, #0x81
beq term_done
strb r1, [r0]
adds r0, #1
adds r2, #2
b compact_loop
term_done:
movs r1, #0
strb r1, [r0]
adds r0, #5
subs r2, r0, #5
shift_loop:
ldrb r1, [r2]
strb r1, [r0]
subs r0, #1
subs r2, #1
cmp r2, r3
bge shift_loop
movs r2, #0x4E
strb r2, [r3, #0]
movs r2, #0x61
strb r2, [r3, #1]
movs r2, #0x6D
strb r2, [r3, #2]
movs r2, #0x65
strb r2, [r3, #3]
movs r2, #0x20
strb r2, [r3, #4]
movs r2, #0
pop {r0, r1}
b 0x08072618
band:
ldr r3, =0x0200DFF8
ldrb r2, [r3, #0]
strb r2, [r3, #14]
ldrb r2, [r3, #1]
strb r2, [r3, #15]
ldrb r2, [r3, #2]
strb r2, [r3, #16]
ldrb r2, [r3, #3]
strb r2, [r3, #17]
ldrb r2, [r3, #4]
strb r2, [r3, #18]
ldrb r2, [r3, #5]
strb r2, [r3, #19]
ldrb r2, [r3, #6]
strb r2, [r3, #20]
ldrb r2, [r3, #7]
strb r2, [r3, #21]
ldrb r2, [r3, #8]
strb r2, [r3, #22]
ldrb r2, [r3, #8]
strb r2, [r3, #13]
ldrb r2, [r3, #7]
strb r2, [r3, #12]
ldrb r2, [r3, #6]
strb r2, [r3, #11]
ldrb r2, [r3, #5]
strb r2, [r3, #10]
ldrb r2, [r3, #4]
strb r2, [r3, #9]
ldrb r2, [r3, #3]
strb r2, [r3, #8]
ldrb r2, [r3, #2]
strb r2, [r3, #7]
ldrb r2, [r3, #1]
strb r2, [r3, #6]
ldrb r2, [r3, #0]
strb r2, [r3, #5]
movs r2, #0x4E
strb r2, [r3, #0]
movs r2, #0x61
strb r2, [r3, #1]
movs r2, #0x6D
strb r2, [r3, #2]
movs r2, #0x65
strb r2, [r3, #3]
movs r2, #0x20
strb r2, [r3, #4]
movs r2, #0
bl 0x08028424
ldr r3, =0x0200DFF8
ldrb r2, [r3, #14]
strb r2, [r3, #0]
ldrb r2, [r3, #15]
strb r2, [r3, #1]
ldrb r2, [r3, #16]
strb r2, [r3, #2]
ldrb r2, [r3, #17]
strb r2, [r3, #3]
ldrb r2, [r3, #18]
strb r2, [r3, #4]
ldrb r2, [r3, #19]
strb r2, [r3, #5]
ldrb r2, [r3, #20]
strb r2, [r3, #6]
ldrb r2, [r3, #21]
strb r2, [r3, #7]
ldrb r2, [r3, #22]
strb r2, [r3, #8]
b 0x0807261C
"""

HEADER = (
    "# class-A keyboard-flow header fix: marker-ext cave 0x080725FC first marker\n"
    "# check (0x08072602 bne -> cave 0x08072900). In keyboard flow the dance has\n"
    "# overwritten row-0 BUF (0x0200DFF8) with the bare player name, so the producer\n"
    "# would measure the name alone (2 glyphs) and the draw clips \"Name AA\" to\n"
    "# \"Na\". The cave gates on row-0 BUF (other rows keep the original producer\n"
    "# call), shifts the 9 dance bytes right by 5, writes \"Name \", then calls the\n"
    "# producer with r2 = 0 (descriptor byte2 for row 0): the marker-ext path would\n"
    "# pass r2 = [BUF] word, whose bit1 sets the vertical plot flag. Exits at the\n"
    "# cave's own bl 0x08028424; r0/r1 preserved. Stage order: after\n"
    "# (pass 237) the shift path first compacts the dance normalizer's\n"
    "# (glyph, attr) cell pairs to stride-1 glyphs - raw shifting terminated\n"
    "# the producer on the first 0x00 attr byte (\"Name A\" for \"AA\").\n"
    "# nameentry_reorder_hook (places the dance cave) and record_hdr.\n"
    "# Scene gate (pass 235): prepend only when the flags struct at r1\n"
    "# has [0] == 0x0D (record-panel header); the name-entry band's\n"
    "# creation fires through the same path with [0] == 0x59 and wants\n"
    "# the bare name - the ungated cave left its seed field blank.\n"
    "# Generated by tools/build_record_hdr_hook.py - do not hand-edit.\n"
)


def main():
    from keystone import Ks, KS_ARCH_ARM, KS_MODE_THUMB
    ks = Ks(KS_ARCH_ARM, KS_MODE_THUMB)
    enc, _ = ks.asm(ASM, addr=0x08072900)
    blob = bytes(enc)
    assert len(blob) < 512, len(blob)  # free run 0x72900-0x72D7C
    assert b"\xf8\xdf\x00\x02" in blob, blob.hex()
    enc2, _ = ks.asm("b 0x08072900", addr=0x08072602)
    assert bytes(enc2).hex() == "7de1"
    enc3, _ = ks.asm("bne 0x08072618", addr=0x08072602)
    assert bytes(enc3).hex() == "09d1"
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(HEADER)
        f.write("468482\t09d1\t7de1\n")
        f.write("469248\t" + "00" * len(blob) + "\t" + blob.hex() + "\n")
    print("wrote", OUT, len(blob), "bytes")


if __name__ == "__main__":
    sys.exit(main())
