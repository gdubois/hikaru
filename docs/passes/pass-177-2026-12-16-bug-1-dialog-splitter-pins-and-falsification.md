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