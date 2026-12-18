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
Bug stays OPEN as U5 in `docs/passes/open-bugs.md`. No ROM change landed this pass; the
reproduction route and the measurements above are the deliverable.

## Addendum (same day, continuation): writer pinned, transport still open
- **Writer pinned.** Exact-address watchpoint `--addr 0x06015905` (char-data run from the
  f5240-vs-f5360 diff): 3 hits over f4800-5400, one per commit, `pc=0x08005188
  lr=0x080050A3 addr=06015904`. The writer is the THUMB routine at `0x08005084`-`0x080053BC`.
  Its commit loop `0x515E-0x519C` stores three words to `[r4]`,`[r4+4]`,`[r4+8]`:
  word0 = `[sp,#0x58] + r1` with `r1 = r2<<14`; word1 = `r1 + literal + ([sp,#0x68]<<5)`;
  word2 = `([sp,#0x6c]>>1) | 0x80000000`. Per call `[sp,#0x58] += ip` (ip = 0x20) and
  `[sp,#0x68] += r6`. Register dump at the hit is untrustworthy (r4=0xD4 cannot address
  VRAM); the literals and the sp slots are the real state.
- **Map rows are not CPU-written.** Exact-address watchpoints on the five map offsets that
  change across a commit (`0x0601D154`, `0x0601D5C4`, `0x0601D5D0`, `0x0601DF9A`,
  `0x0601E584`): 0 hits f4800-5400. No DMA-register writes at commit frames either. The
  row-write transport is unresolved (repeating DMA, or a compositor reading the char-data
  word the writer updates).
- **EWRAM/IWRAM per-commit battery (changing values only):** one word `0xA6 -> 0xFFFFFFA6`
  at `0x02006000` (pc `0x08004DAA`) and the composer's same-value byte at `0x0200E000`
  (pc `0x080254F0`); the rest are UI-state writes with constant values. No canvas writer
  per commit in RAM.
- **Caret sequence re-measured** (fixed classifier, band y4-22): left bracket x = 122 at
  slot 2, 138 at slot 3 (+16/slot, same as JP base); glyph ink 89/97/105 (8 px pitch).
  Correct narrow caret would sit at `89 + 8*slot + 1`.
- **Trap recorded:** the `work/cursorrepro/vf5220.bin` / `vf5400.bin` pair is dead -
  byte-identical (md5 `977755a8e3e5ee6bb9b6093c2764dee0`), a broken dump series. Diff the
  `vramNNNN.bin` series (5190/5200/5220/5230/5240/5360/5420) instead.
- **Delegated:** scout `CaretRe` (2026-12-17) is RE-ing the `0x5084` function bounds, its
  caller chain and the 16 px pitch constant; patch proposal returns before any ROM edit.

## Addendum (continuation 2, same day): fix landed - caret 8 px pitch hook + gate green

`CaretRe` resolved the transport to a re-render hook: the caret X is **object0's OAM shadow
halfword** (`r5 = 0x02005F98`), stored by the caret writer and DMA'd to the OAM X byte - which is
why every BG map-row watchpoint was silent (the caret is an object, not a map cell). The writer's
16 px step is the engine's full-width JP slot pitch; the EN glyphs advance 8 px, so the bracket
drifts +8 px per committed character.

**Fix** - `tools/build_caret_hook.py` emits `patches/caret_u5_hook.tsv` (3-col: offset / old /
new), 2 rows, both verified byte-exact against the JP base and capstone-decoded (ARMv4T / Thumb-1,
no T32):
- gate site `0x08005814` (ROM off `22548`): `08436880` = `orrs r0,r1` + `strh r0,[r5,#2]` is
  replaced by `9af074fb`, a 16-bit-pair **BL** (bit12=1; a BLX bit12=0 would flip the CPU to ARM
  on the THUMB cave) to the cave at `0x0809FF00`.
- cave `0x0809FF00` (ROM off `655104`, a 20-byte zero run in the JP base): for object0 only
  (`r5 == 0x02005F98`) re-renders `caretX' = (caretX + 90) >> 1 = 90 + 8*slot`, then replays the
  original `orrs` + `strh` and `bx lr`; every other object falls through the gate untouched.

**Cave usage** recorded in `docs/re/caves.tsv` - `caret_gate_5814` (0x5814, 4 B, gate, live) +
`caret_cave_9ff00` (0x9FF00, 20 B, cave, live), owner `caret_u5_hook`; no overlap with any other
resident. **Stage wired**: `tools/stages.py` (last in the order) + `tests/test_stages.py`
`FROZEN_ORDER`.

**Gate**: `tools/caret_pitch.py` (pure pixel logic; shots from `mgba_run.py --route
tools/routes/name_entry_caret.txt`) measures the caret left edge + asserts the per-slot advance
(`--expect 8`); `tests/test_caret_pitch.py` pins the contract on synthetic shots - it must pass the
8 px pitch and FAIL the 16 px engine pitch it was written to catch.

**Verification** (build `0b8c7be50a86d0b270c41fc2ad4156c11fe48f8a`): the `name_entry_caret` shots
are byte-identical (md5) across runs and `caret_pitch.py --expect 8` reports the caret advance
`[8]` where the unfixed engine steps 16 px. Full `tools/check.py` green. U5 closed in
`docs/passes/open-bugs.md`.