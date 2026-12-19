## Pass 228 (2026-12-19): class-A RE deep-dive - nameentry hook force-block decoded - generic row-force trampoline, not a composer - scene name-drop remains unpinned

Slice: coordinator continuation of the pass-227 follow-up (user "deep dive" investment). Goal per
pass-227: name the scene string-composition site that drops the player name from the record header
(crt_record + record_details).

## Measured (EN build ROM `build/Hikaru no Go (English).gba`, capstone THUMB, read-only; no build, no shots)

### Hook layout 0x725B8-0x7266E
- **0x725E0-0x725FA is a LITERAL POOL, not code.** The earlier "cbz r4 / lsls / svc #0xf8"
  disassembly of this range was data misread as instructions. Words (LE): 0x0200B154, 0x0200DFF8,
  0x0200B158, 0x0200DFFC, 0x0200B15C, 0x0200E000, 0x0802538B.
- **0x725B8 front-end (the "reorder")**: `ldrb` flag byte [0x0200B154]; if zero, branch to the
  force-block. Else copy word[0x0200B154]->[0x0200DFF8], word[0x0200B158]->[0x0200DFFC],
  byte[0x0200B15C]->[0x0200E000], then branch to the force-block. This moves name-entry data into
  the row working buffer (EWRAM 0x0200Dxx).
- **0x725FC force-block** (the pass-221 trace site; producer entered with lr=0x0807261C):

      ldr  r3,[pc,#0x20]      ; r3 = 0x40814081 (literal 0x72620)
      ldr  r2,[r0]     cmp r2,r3    bne out   ; r0[0] != marker -> skip reset
      ldr  r2,[r0,#4]  cmp r2,r3    bne out   ; r0[4] != marker -> skip reset
      ldrb r2,[r0,#8]  cmp r2,#0    bne out   ; r0[8] != 0      -> skip reset
      str  r3,[r0,#8]   str r3,[r0,#0xc]      ; slot [8]/[0xc] := marker
      movs r2,#0         strb r2,[r0,#0x10]   ; slot [0x10] := 0
      out: bl  #0x8028424                   ; row producer, r0/r1/r2 UNCHANGED
           ldr r3,[pc,#4]  bx r3            ; tail-jump 0x0802538B (literal 0x72624)

- **0x72628+**: separate bounds-check helper (push / subs r4,lit / cmp #0x3f / lsr #3 / cmp #5),
  not part of the force-block.

## Ruling
The force-block composes NO string and sets NO producer argument: it only resets an "empty" row
slot (slots[0]==slots[4]==0x40814081, byte[8]==0) and passes r0/r1/r2 straight to the producer,
then tail-jumps into the normal compose continuation at 0x0802538B. So the hook is NOT the
record-header composer. The string it forwards is already missing the player name (pass-227), so
the drop is upstream in the scene's composition — consistent with pass-224 (append site falsified)
and pass-227 (producer entered with a name-less string). The hook neither drops nor repairs the
name; it is ruled OUT as a fix site.

## Not done / next step
The record-header scene's composition site remains unpinned. Naming it needs either a glyph-table /
row-type-style map for the producer's arguments or an emulator watch on the scene buffer — deeper
RE than this bounded pass. Class-A known-limit (pass-227) stands; a fix is a follow-up on user
say-so.

## Tree state
Docs-only: this entry plus its status.md Resume/Pass-log line. No ROM / stage-TSV / cave / test
change; no build.py, no qa_shots, no images committed. The EN build ROM was read-only trace input.