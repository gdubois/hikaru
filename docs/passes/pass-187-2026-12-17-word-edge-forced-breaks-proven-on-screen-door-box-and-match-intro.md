## Pass 187 (2026-12-17): word-edge forced breaks proven on screen - door box and match intro

Open-bugs U3 closure slice (mid-word dialog wraps, `build/hyphenation.ss0`). The data side had
landed before this pass (script.tsv en cells carry the forced-break control at word edges;
tools/dlgwrap.py gates the corpus at 0 offending rows); what was missing was proof that the
drawn dialog box breaks AT those controls. Proven on scratch (`work/gfx/p188/scratch.gba`).

### On-screen evidence (vision-read, crops in work/gfx/p188/)
- Door box, route work/gfx/p176diag/r4.txt f9500 (`shots_en/scratch_gba_f009500.png`,
  crops `box9500_4x.png`, `box9500_L2_8x.png`, `box9500_L3_8x.png`): L1 "The game is ending."
  clean; the L1->L2 break sits exactly at the ↓ = word edge ("ending." | "Please"); no stray ↓
  glyph anywhere; the old @NEWLINE@/@BBUTTON@ literals are gone.
- Match-start intro, tools/routes/match_start.txt f17800 (`shots_match/scratch_gba_f017800.png`):
  row 0x3148ad (a row U3 CHANGED - old en carried no ↓) shows L1 `Akari "Alright, I'll do my` /
  L2 `best`; the break is exactly at the ↓ = word edge; no stray glyph.
- Freeplay side panel, tools/routes/freeplay_side.txt f14000 (`shots_side/`): label panel only,
  no dialog box and no ↓ cell routes to it - negative control, consistent with dlgwrap's
  SKIP_OFFSETS (0x68d5c/0x68d80) being unrouted.

### Splitter-side live pin (same scratch, f9500)
EWRAM dump (`work/gfx/p188/ewram9500.bin`): the slot buffer at 0x0200e154 holds exactly three
NUL-terminated segments at stride 0x20 - "The game is ending. " (20), "Please turn off the
power. " (27), "Press B: Return to title" (24). The splits land precisely on the two ↓ cells;
every segment is <= 28 cells; no ↓ byte and no token literal survives into the slots. ROM side:
pointer 0x282e8c -> overlay string "The game is ending. ↓Please turn off the power. ↓Press B:
Return to title" (the new en is in the scratch image; the JP original string is absent).

### Static pins of the shared writer (scratch ROM, capstone thumb disasm)
0x08026df8 `cmp #0x81` / 0x08026dfe `cmp #0xab` recognize ↓ (0x81AB): NUL-terminate the slot
(0x08026e12), slot stride `r6 += 0x20` (0x08026e14), line counter +1 (0x08026e1c), fill reset
(0x08026e20), skip 2 source bytes - the control is consumed, never drawn. Capacity wrap
`cmp #0x1a` at 0x08026e74-0x08026e90 plus pass-177's `cmp #0x1b` pins = 28 cells per slot; slot
cap `cmp r1, #2` at 0x08026fcc = 3 slots. The 0x8740 '@' + trail 0x54/55/56 path
(0x08026e24-0x08026e64) is the engine's @TOKEN@ mechanism the old en literals went through.

### dlgwrap verdict
Model confirmed on all four axes: BREAK = ↓ = 0x81AB as emitted by the build, CAPACITY = 28,
SLOTS = 3, menu rows unrouted. No change to tools/dlgwrap.py or tests/test_dlgwrap.py.

### Residual gaps (flagged, not U3)
1. Door L2/L3 pixels still show the renderer-side continuation crush: clean for ~4-6 glyphs then
   half-pitch crushed, and L3 starts at slot-2 cell ~9 ("Press B: " prefix skipped). Slot bytes
   are correct and L1 is clean, so this is the pass-177 open draw range (0x080267f8-0x0802696e,
   0x08027344-0x08027446), not a wrap failure. U3's wrap proof rests on the EWRAM slots, the
   L1->L2 break position and the static pins for those lines.
2. No JP-vs-EN door pair on screen: JP enters the bedroom by f6200 and never opens the box across
   the r4 sweep f6000-f12540 (box-band ink flat 1981-2046 over 33 frames); r4 is EN-tuned
   (pass-177). The JP door row's ↓ byte is proven in ROM plus the shared writer pin above.
3. Classroom intro rows whose JP side carries ↓ (e.g. 0x2707b8) stay unreachable on EN scratch:
   lesson_panel + w9p.sav misses the monitor trigger on EN (f8000 = bedroom, no box).
4. Side effect of an earlier lesson_panel probe (`--sav work/qa/tsg/w9p.sav`): mgba_run writes
   SRAM back after the run, so post-run state is in-hub; the route header says every hub object
   replays the intro, so the seed stays functionally equivalent. Awareness flag only.