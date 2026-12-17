## Pass 206 (2026-12-17) - nameentry caret advances 16px vs 8px glyphs reproduced writer unpinned

## The ask
User reopened after 0.7.11: "The cursor at name entry is not at the right place when I
choose the letters." Reproduced on the built ROM with the promoted route
`tools/routes/name_entry_caret.txt` (scratch runs under `work/cursorrepro/`).

## Measurement (pixel bboxes, lavender dash pixels, mgba shots)
- Caret box y7-19 in every frame; bbox x: f5220 (122-134) build AND base; f5400
  (138-150) build AND base. Caret advance per commit = +16 px in both builds.
- Build glyph ink starts 89 / 97 / 105 (8 px pitch, the shipped namewidth hook);
  base JP glyphs advance 16 px. Base caret = 89 + 16k (aligned). Build caret =
  89 + 16k too: the caret writer keeps the engine's 16 px slot pitch while the
  hook moved the glyphs to 8 px, so the gap after the last glyph grows 8 px per
  slot (slot 3: glyph ink ends 112, caret starts 138).
- The yellow grid-selection cursor is NOT the complaint: identical bboxes base vs
  build at f5220 (32-46, 46-60) and f5400 (80-94, 46-60).

## Where the caret is not (all dead, do not re-run)
- Composer `0x25494-0x25574` fully disassembled: stride-2 clear loop + glyph blit +
  attribute OR loop; no caret math, no slot x.
- Keypad state machine `0x1a988-0x1ac36`: slot inc/dec at `0x1ab74`/`0x1ab90`
  (D-pad), slot read at `0x1ac1e` feeding the pair-store hook site `0x1ad68`,
  composer call `bl 0x21648` at `0x1ac2c`. No `lsls #4`/`adds #0x10` on the slot
  anywhere in the machine: caret x is not computed here.
- CPU watchpoint on the changing map rows (`0x18080:0x80`, vramfull map convention
  0x18000+), armed f5300, through commit f5420: 0 hits -> the row writes are not
  CPU stores at that address (DMA, or a different surface entirely).
- VRAM diff f5230 vs f5420: only `0x15905` (117 B char data), map rows
  `0x18040`/`0x18080` cells 16,20 (tiles 0x3b48 / 0x8e45) and `0x180c0` cells 8,12
  (0x4498) change. None of those cells reconciles with the caret pixel bbox under
  ANY uniform BG scroll: 8c - s = 138..150 needs s = -10 for c=16 and s = +10 for
  c=20, so the caret art is not on the BG0 map rows at all.
- WRAM diff f5230 vs f5420 regions: 0x5154, 0x55c4, 0x5f9a (65 B, stride-8
  descriptor list, no x field), 0x6584, 0x6614, 0x86a4, 0xb14c (keypad copy),
  0xcf64, 0xd440, 0xd4bc, 0x11039. No region decodes as a 32x2 map-row canvas.
- OAM: no sprite entries with y 0-40, x 90-180 at f5230/f5420 (vramfull 0x10000
  and the dedicated oam region).
- ROM scan for a slot->offset lookup table (u8/u16, pitches 2/16, strides 0-7):
  zero hits. Caret offset is computed in code, not tabulated.
- Layout trap paid for: `--dump vram` over-reads past 0x18000; bytes >= 0x1C000 of
  a 0x20000 vramfull dump are host memory (x86-64 code seen there), not VRAM. The
  BG maps live at 0x18000-0x1BFFF per the mgba_run help line.

## Next probes (queued, not attempted here)
1. Pin BG0HOFS/VOFS + BGCNT decode properly (the repo probe REGS list decodes
   ambiguously; a wrong scroll invalidates every cell<->pixel reconciliation above)
   before touching map cells again.
2. Watchpoint battery on the nine WRAM canvas candidates above, type=change,
   armed just before a commit; the writer pc is the fix site.
3. DMA-source trace (mGBA GDB session) if the battery stays silent: the row writes
   may come from a canvas whose WRAM address is only written once per scene.
4. Fallback if the writer stays unpinned: hide the caret (its slot information is
   already carried by the glyph advance) - needs the caret tile index, which probe 1
   or 2 yields.

## State
Bug stays OPEN as U5 in `docs/passes/open-bugs.md`. No ROM change landed this pass;
the reproduction route and the measurements above are the deliverable.