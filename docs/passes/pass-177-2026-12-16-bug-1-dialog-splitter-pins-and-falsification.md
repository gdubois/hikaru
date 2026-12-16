## Pass 177 (2026-12-16): Bug 1 dialog splitter pins and falsification

Open-bugs 1 (Teacher classroom dialog garble) diagnosis closed; fix slice (Main ladder 2026-12-16,
L1/L2/L3) executed and stopped at L3: **nothing shipped**. This entry records the pins, the dead
leads, and the exact unclosed instruction ranges so the next slice does not re-hunt them.

## Repro and specimens

- Route `work/gfx/p176diag/r4.txt` (boot 900 f, 4-char name entry + OK, bedroom wake-up, walk right
  to the door) on scratch `work/gfx/p176diag/scratch.gba`: door box specimen at f9300-f9600
  (`work/gfx/p176diag/r4/scratch_gba_f009500.png`): L1 `The game is ending. ` clean at 8 px pitch;
  L2 `Plea` normal then a crushed uniform-pitch run (`se turn off the power. @` squeezed to ~4 px
  pitch); a faint gray crushed run between L2 and L3; L3 `@BBUTTON@: Return` at double pitch,
  clipped at the right frame, ` to title` absent from screen.
- The Teacher line itself (script.tsv:125) is unreachable by every route in the repo: r1-r13 plus
  `tools/routes/classroom_speaker.txt` (pure `60 a` mash) all terminate in the bedroom
  (`r15/`, `r16/` shots f6000-f11500). The Teacher specimen stays the user's crops
  (`work/qa/p176/wrong_rendering_4x.png`, `wrong_garble12x.png`): L1 `Teacher "Everyone, today I'l`
  clipped at the border, L2 starts with an `l`-shaped glyph then a 4-char normal run, fragment =
  `introduce our new student.` (27 glyphs) crushed to ~10 cells (~3.4 px pitch). Same writer
  signature as the door specimen: 4 normal glyphs on the continuation line, then crush.
- Box interior measured 224 px = **28 cells** (frame x 8-232 in the 240 px shot); capacity 28 is a
  code constant, see below.

## Pins (address level, scratch ROM, thumb)

Writer/splitter function body spans 0x08027000-0x0802726x (disasm window starts MID-FUNCTION:
the copy-loop head and fill init live before 0x08027000 - dead lead, out of window):

- Row struct `r8 = 0x0200E104`; slot buffer base = `r8+0x50 = 0x0200E154`; slot stride 0x20.
  Struct writes: slot base/count at +0x30/+0x34 (0x08027148-0x08027150), coords +0x20/+0x24,
  flag byte 0x0200E150 |= 0x40 (0x0802719e) and |= 1 (0x080271bc), literal pool 0x080271d8 =
  0x0200E150.
- Capacity = 28 chars/slot: `cmp r0, #0x1b; ble` at 0x080270ee (in-copy wrap) and 0x080270ac
  (post-loop wrap); wrap NUL-terminates at slot+28 (0x080270f2-0x080270f6, 0x080270b0-0x080270b6).
  The capacity-wrap copy loop 0x080270d0-0x080270ec is SINGLE-EMIT (char at fill, fill+1, wrap at
  28): the Teacher boundary double-emit is NOT in the capacity wrap - dead lead closed.
- Slot count cap 3: `cmp r3, #2; bgt` (NUL term only slots 0-2) at 0x08027134 and `cmp r4, #2;
  ble` (clear 3 slots) at 0x08027180.
- SJIS lead/trail pair path 0x08027012-0x0802706c (`ldrb [r4] == 0x81`, trail in {0x41,0x42,0x43,
  0x44}) sets a per-slot bit at +0x38, calls 0x08060d5c, then advances the FILL index by 3
  (0x08027062-0x0802706c) while skipping 2 source bytes (0x0802702a-0x0802702c). Hypothesis for
  the 25-char chunk 3 (25 + 3 = 28): chunk 3's fill started at 3. UNCONFIRMED - dead lead, do not
  re-run without new evidence.
- EWRAM slot bytes at f9500 (`work/gfx/p176diag/ewram_r4.bin`): slot0 = `The game is ending. `
  (20, v-token `\x81\xab` correctly stripped), slot1 = `Please turn off the power. @` (28,
  capacity wrap mid `@NEWLINE@`), slot2 = `NEWLINE@@BBUTTON@: Return` (25 + 7 NUL; ` to title`
  dropped). Screen L3 shows the literal `@BBUTTON@:` (token not consumed) at 2x pitch.
- Renderer: crushed-run pixels match NO 8x8 char tile anywhere in VRAM (full tilemap scan miss) ->
  corruption is render-side pitch/glyph-table state, not data. Renderer entry NOT pinned: no
  address in hand; the print path disasm window contains only the splitter.

## Tool trap

`tools/shared/tools/ramwp.py` mGBA watchpoints false-negative in this environment: its own
documented example address 0x02008788 reports 0 hits over a busy window, and the live slot buffer
0x0200E154 (proven written by the EWRAM dump) also reports 0 hits over f8000-f9800 (rw). Zero-hit
ramwp runs are uninformative here; pinned writers by dump-diff + static disasm instead. Recorded in
`docs/skill-gotchas.md`.

## Fix-slice verdicts (Main ladder 2026-12-16)

- L1 (split-loop store patch 0x08027132-0x08027160): ATTEMPTED, NOT SHIPPABLE. No safe byte patch
  derivable: the region 0x08027132-0x08027150 is NUL-terminate + base/count stores (correct as
  observed), the boundary off-by-one is not in the capacity wrap (single-emit, closed above), the
  25-char truncation's origin (fill+3 punct path) is unconfirmed, and the function head / copy-loop
  init is outside the disasm window. Patching blind would risk the clean 20/28 chunks.
- L2 (renderer per-line pitch state): NOT PINNED - renderer entry unknown; unclosable in budget.
- L3: ship nothing. Falsification per layer as above.

Unclosed instruction ranges for the next slice: <= 0x08027000 (function prologue, copy-loop head,
fill init); 0x08027012-0x0802706c (punct fill+3 semantics); renderer entry (unaddressed).

## Artifacts

`work/gfx/p176diag/`: scratch.gba, r4.txt, r4/ f9300-f9600 shots, r15/ and r16/ bedroom shots,
ewram_r4.bin, vram_r4_9500.bin, disasm_writer_bug1.txt, r4_box4x/box12x/top8x crops.
User crops: `work/qa/p176/wrong_rendering_4x.png`, `work/qa/p176/wrong_garble12x.png`.
`work/gfx/p176diag/`: `disasm_printer_pass149.txt` (0x28424-0x28C00 trio), `disasm_consumer_27000.txt`
(0x27000-0x27400), `ewram_jp_r4.bin`, `jpsweep/` f9500-f13000, `r4_jp_9500.png`.

## Closing paragraph (final slice 2026-12-16, DlgWrap): consumer pin + falsification

Literal-pool reference scan over 0x08027000-0x08028740 (per-instruction `ldr [pc,#imm]` pool
resolution, backward-search per pool word) yields a finite consumer list, not a window scan:
flag 0x0200E150 referenced at 0x0802719e and 0x080271bc (the writer's flag stores, matching the
pass-177 pins); splitobj 0x0200E104 at 0x080271dc, 0x080271fc, 0x0802722c, 0x0802729a, 0x080272f4,
0x08027332. Cross-check: row-table base 0x02010838 is referenced only at 0x080283b4, 0x080283e6,
0x08028436, 0x0802859c, 0x08028678 - all inside the 0x08028424/0x08028590 trio - and nowhere in the
consumer window; combined with the f9500 EWRAM dump (row table 0x02010894 holds one inactive
slot00, fl=0x10, cap=8, 0xF3 filler) this closes the void result: the door box is not rendered by
the trio, and the trio cannot be diffed EN-vs-JP on this scene.
Pipeline shape now pinned: splitter cell writer 0x08027000-0x080271d6 stores one byte per cell to
r8+0x50 (slot 0x0200E154), line stride 0x20, wrap when the cell counter passes 0x1b (28 cells/line),
line counter capped at 2 (three lines), splitobj+0x30/+0x34 = current-line cell count / line index,
+0x38 vs +0x3c sets flag 0x40, then +0xc &= ~0x3e, +0x40/+0x44 zeroed, flag 0x0200E150 |= 1.
Mode-bit setters for splitobj+0xc at 0x080271dc (clears 0x11, sets bit 2) and 0x080271fc (clears
0x05, sets bit 4). Window/pos writer 0x0802721c (gated on splitobj+0xc != 0; three halfwords at a
6-byte stride from splitobj+pool; bl 0x800540c; +0x4c bit ops). Slot clearer 0x08027294 (0x10-byte
memset via 0x8007420). Palette/flag setter 0x080272f0 (+0x48 = arg, +0x4c |= 0x80, bl 0x8008ad0 on
[splitobj+8]). Glyph blitter 0x08027324-0x080274c0: cell-index arithmetic with an r6==3 special
branch, glyph tile pointer via 0x8028bc0 (the same glyph table the trio's 0x08028ac8 reads), dest =
pool-base + row<<8 + 0x110 + cell<<5, tile copy via 0x80274c0 with a palette arg - the same
copy-width-vs-glyph-table-stride geometry that produces the observed squeeze when the width selector
is stale.
NOT CLOSED in budget (task 2 of the bounded plan): which splitobj+0xc mode bit the r6==3 vs else
branch of the glyph blitter consumes as the copy-width selector, and why chunks 2+ keep chunk 1's
selector after the first four clean cells. Unclosed range: the branch select inside
0x08027324-0x080274c0 plus the caller that feeds its r1/r2/r3 per chunk (caller lies before
0x08027000, outside every disasm window taken). No hook was derived, nothing shipped, and per the
plan this paragraph is the falsification close: bug 1 stays OPEN for fix with the consumer site
list above as the standing pin set. JP live state diff blocked: route r4 tuned on the EN name
keyboard never completes JP name entry (JP base bedroom at f9500 through f13000, `jpsweep/`); a
JP-tuned route is prerequisite. Tooling notes for the next probe: capstone op_str wraps register
operands in quotes (`ldr 'r3, [pc, #0x18]'`), and Python binds `& ~3 + n` as `& (~3 + n)` - pool
resolution must parenthesize `((addr + 4) & ~3) + n`.

## Final falsification paragraph (last slice 2026-12-16, DlgWrap): caller scan + mask-match table

Caller scan (task 1, CLOSED): BL/BLX from 0x08026800-0x08027000 into [0x08027000, 0x08027500) =
exactly five sites, all `bl 0x08027324` (the glyph blitter): 0x080267a8 (chunk-body blit),
0x08026840 (row-tail fill loop), 0x080268f2 (per-chunk cell loop), 0x0802698e and 0x08026a0e
(cursor/marker draws). The per-chunk draw caller is the loop 0x0802688e-0x0802696e around 0x080268f2:
per cell it reads the slot row byte (two bytes combined when the 0x08028c50 lookup returns nonzero),
calls 0x08028c50 on slot[line*32 + x] for the width class into r2, calls the blitter with
(r0 = {x, line} struct at sp+0xa8, r1 = cell code, r2 = width class, r3 = palette byte), then advances
x by 2 or 1 per the class and compares against the box width words at [r7+0x20]/[r7+0x24]
([r7+0x28]/[r7+0x2c] for the second loop). Chunk head / line advance pinned at 0x080267f8-0x08026812:
when the line counter [r8+4] <= 1 it is incremented and the cell counter [r8] reset to 0 - the same
three-line cap the splitter writes (line counter capped at 2).

Mask-match table (task 2, premise FALSIFIED): setters write splitobj+0xc mode bits - 0x080271dc
(ands ~0x11, orr bit 2), 0x080271fc (ands ~0x05, orr bit 4); consumers of +0xc are gates only:
window/pos writer 0x0802721c (`ldr r0,[r4,#0xc]; cmp #0; bne`), slot clearer 0x0802729c (same gate).
The glyph blitter 0x08027324-0x08027512 contains ZERO reads of `[reg, #0xc]` and zero ands/orrs
masks matching any setter constant; its copy-width selection is the r2 argument (nonzero = glyph
present, 0x08027356) plus an `r6 == 3` branch (0x080273d0) that switches the tile copy between the
16-byte (64-byte via 0x080274c0, 4 batches at +0x20/+0x40/+0x60 over a +0x60 head) and 8-byte
(32-byte) paths - the geometry that halves visible pitch when a 64-byte copy lands on a 32-byte
cell stride. The caller's own flag ops (0x08026a12-0x08026a4c: ands ~9, ~3, ~2, 0xc4) target the
window struct flag byte at r10, not splitobj+0xc. So no mask in the blitter matches any setter
constant: the "stale +0xc mode bit consumed by the blitter" hypothesis is dead for this path. The
true per-cell width selector is the 0x08028c50 lookup result; why continuation chunks take the
half-pitch copy path (r6 value at 0x080273d0, and what feeds the {x, line} struct at the chunk head)
stays open, with its range now bounded to 0x080267f8-0x0802696e + 0x08027344-0x08027446.

No hook derived (task 3 gated on 1+2 closing; 2's premise falsified), nothing shipped, no string-side
dodge. Bug 1 final state: diagnosis fully falsified-to-bounds, fix slice still open with the caller
list, gate list, and bounded open range above as the standing pin set.
