## Pass 168 (2026-12-15): band-plate widen GO geometrically but the template plan is falsified - the display band is row2 and the cell-count source is the next pin

The 8-char reland gate: the name band plate is 5 cells (80 px, purple #39107B, screen x81-159) and
clips glyphs 6-8 on the grey. This entry consolidates the four-turn probe chain (168 -> 168d); the
scratch trial (168e) is pending. Scratch-only throughout (work/gfx/p168*, work/gfx/p168c/); no
build.py / build/ / qa_shots.

## Verdict

**GO.** Right of the plate on the band row is grey gradient chrome plus the band's own engine-drawn
empty-cell bracket markers - no non-band art occupies the widen span (x160-208). The glyph writer
already places glyphs 6-8 (they render on the grey today with the input stack applied); the clip is
purely the plate art. The surgery is template-level, not tilemap edits and not a ruling-44 repaint.
[168f correction: the template plan is FALSIFIED by scratch trial - the template feeds staging row1
only; the visible band is row2 @0x60000080, composed by the entry-loop path. Geometric GO stands;
the widen target is the row2 cell-count source. See Continuation (168f).]

## Band-row cell map (168, re-measured 168c)

- x0-80 (display cols 0-9): grey gradient chrome. x81-159 (cols 12-21): purple plate, y4-22, 5 cells
  at 16 px pitch; dark top border y3 under the plate span only.
- y25: full-width dark divider #525252 (scene chrome the plate sits on).
- x160-239 (cols 22-31): grey chrome + engine-drawn empty-bracket markers (overflow scenes draw them
  at x160/176/192/208, 16 pitch); markers are tilemap entries that vanish when cells fill.
- Adjacent scene art: grid at y~55, left blue dashes start x~20 y30+. Nothing on the band row.

## Writers pinned (168b)

- Band composer fn `0x080041FC` (thumb): entry loop `0x080041A2`, row loop `0x080043F8-0x4452`,
  2-bit cell-type discriminator (glyph/marker/empty) at `0x080042BE`.
- Display is a per-frame DMA2 blit from row builder `0x08005F08` (copy helpers `0x08007474/0x08007460`);
  commits write zero staging rows - glyphs ride the blit. (168c later proved the blit is not the clip.)
- Input copy loop `0x08060DD4` (r4 = EWRAM 0x0200DFF8) + `0x08254C4`.

## Input stack reproduces; clip is plate art (168c)

- Live-8 stack from `work/gfx/p166/nameentry_live8_hook.tsv` (8 rows, old bytes asserted) + two
  trampoline fold retargets (`0x080725BE 0B->1D`; `0x080725D8-DB B5F724FF->10E00000`) reproduces the
  proven scratch byte-identically.
- 8 commits land at 0x0200DFF8; **no reboot on the 7th commit**; confirm completes; scene exits.
- 8 glyphs render (5 in plate + 3 on grey x161-208) - the glyph writer needs no per-commit patch.
- The coordinator brief's gate-lift address `0x7F0D8` was a phantom; the documented lift is
  `0x0801AA4E/0x0801AC82/0x0801AC8C` = (7,7,8).

## Record table resolved; span is template-driven (168d)

- Record table = EWRAM `0x0200551C`, stride 24 (wrapper `0x3474` literal @ pool 0x34A8); scene ptr =
  base + idx*24 + 0xC (exact, rem=0 x3). Three rows compose at scene init via wrapper `0x3474`:
  idx0 = the band (rec[0x0C] sub bit7 clear -> no width adjust; rec[0x16]=1 source tile base;
  rec[0x18]=5 row bound -> staging rows 0x40-0x140 = band region), template **0x37F004**
  (5x `43 12 11 11` cell groups + chrome margins, 64 B); idx1 = chrome dither row; idx2 = empty.
- Width-mechanism correction: `rec[0x1A]` (offset 26) reads 2 bytes past the 24-byte record = the
  next record's [0x02] (records overlap, hand-packed). 168b's "(rec[0x1A]>>4)*16 = 5->80" does not
  apply to the band - idx0 skips the width loop. **The 5-cell span is template-driven.**
- Template pointer is not a ROM literal (abs/offset scans zero hits). [168e correction: the template
  CONTENT is static ROM 0x0837F004; the zero-hit scan was for the pointer (computed T+0x10, never
  stored). T = 0x0837EFF4 (template-0x10) IS a ROM literal at 0x080FFFAC, read by the scene-
  descriptor writer ~0x0802641A into descriptor S[1] (0x0200F738).]
- Plate face is code/DMA-authored at scene init (word `0xFFFFE1E5` reaches VRAM 0x1280-0x1300 via the
  DMA blit loop; source tile base = rec[0x16]<<6). No ruling-44 repaint needed.

## Surgery shape (pending 168e)

[168f: superseded - see Continuation (168f); the template is not the widen lever.]

1. Widen band template 0x37F004 5->8 cell groups (+3x `43 12 11 11`, +12 B; 12+32+12 = 56 <= 64,
   8 B padding left - arithmetic GO). [168e: origin pinned - in-place patch of the static ROM chunk
   is option B (preferred); option A = repoint ROM word 0x080FFFAC to a new T. Chrome-margin
   asymmetry needs composer-decode confirm or an empirical scratch trial.]
2. Widen the staged face run + DMA length so 8 cells of face reach 0x1280.
3. Glyph side: no change - the force stack already writes 8.
4. Markers: marker cell count must learn 8; covered-cell suppression vs draw-on-plate decided in the
   surgery pass.

## Dead leads preserved

- `ramwp --frames` is TOTAL not window (the early "0 hits" falsification scare); ramwp GPR prints mask
  &0xFFFFFF; dmawp.py is EWRAM/IWRAM-only; bgmap.py map-base bitfield wrong (true base = BGcnt bits
  3-4); map@0x0000 zero-test invalid (staging + per-frame rewrite).
- Template pointers absent from ROM as 32-bit abs AND offset literals - dead as static repoint
  targets. 0x34AC pool misread (true pool 0x34A8). `0x43F8` region as plate authoring loop = it is
  the DMA blit (168b attribution corrected). Tile-index brute scans = ROM noise. mGBA Thumb BP pc =
  bp+3 (masked bp+2). DISPCNT per-BG disable diff; identical-run map scan; 8bpp uniform theory; OAM
  near band (zero objects); bgmap palette-window attribution (contradictory, open).

## Continuation (168e): template origin pinned - static ROM, band-exclusive

- Checkpoint 1 pinned: band template = static ROM chunk 0x0837F004 (64 B; runtime content ==
  composed row). The descriptor writer ~0x0802641A-0x08026436 (called f4568) stores
  T = 0x0837EFF4 (= template - 0x10) into descriptor S[1] (0x0200F738), reading T from ROM word
  0x080FFFAC; S[2] from 0x080FFFB0. Template = T + 0x10 reaches the composer as arg3 via wrapper
  0x3474.
- Exclusivity confirmed: table base 0x080FFFA8 has exactly 1 ROM reference (writer pool @0x080264AC);
  T appears only at 0x0FFFAC; the template pointer itself has 0 literal hits (computed, never
  stored). In-place patch or T-word repoint is band-exclusive - safe.
- Fit reconfirmed on template bytes: 64 B row = 12 B lead chrome + 5 groups (20 B) + 12 B trail +
  20 B padding (0x11 x 20, pos 44-63). 8 groups = 32 B -> 12+32+12 = 56 <= 64, 8 B padding left.
- Corrections: the template is NOT runtime-composed (168d's claim superseded); the content
  watchpoint proposal was structurally empty (ROM read-only) - the correct watch target was S[1];
  168d's "dead as static repoint target" was too pessimistic (T at 0x0FFFAC is the target).
- Caveat: chrome-margin asymmetry (lead 43-prefixed 44/22 units at pos 4/8 vs trail bare 44/22 at
  pos 36/40) suggests the structure may be subtler than chrome+groups+chrome; exact byte surgery
  needs composer-decode confirm or an empirical scratch trial.

## Continuation (168f): scratch trial falsifies the template plan; the display band is row2

- The deferred trials ran on the live-8 scratch (`work/gfx/p168b/scratch.gba`, sha1 `36bca247…`),
  route `p166_4char`, f5450, artifacts under `work/gfx/p168e/`:
  1. Template widened 5->8 groups: **pixel-identical** to baseline; plate still 5 cells.
  2. Template zeroed (64 zero bytes at 0x37F004): full-frame diff 0, yet VRAM diff = exactly
     64 bytes at 0x0040-0x007F (staging row1) -> zero; tile data 0x1280 and everything else unchanged.
- Reading: the composer's row-loop DMA copies the template verbatim into staging **row1**
  (0x60000040), but the **visible band is row2** (0x60000080), written per-cell by a different
  composer path (entry loop 0x080041A2 / art-record source), not the template DMA. Row1 is not
  displayed; the template is irrelevant to the plate.
- FALSIFIED: 168d's "span is template-driven" and 168e's options A (repoint 0x0FFFAC) and B
  (in-place 0x37F004). Dead leads preserved: template-widen lever; template-as-display-source;
  the template->row1 DMA copy is real but dead for the band.
- Display-row tilemap (BG0 staging, stride 0x40, 32 u16 cols): row2 =
  `333 333 044 044 222 022 | 111 021 x5 | 243 111 x8` (left chrome / 5 glyph cells plate-face
  0x111 + glyph 0x21 / bracket markers 0x243 on grey). The overflow markers are engine-drawn
  tilemap entries (vanish when cells fill), not fixed art.
- Geometric fit stands GO: right of the plate on the band row is grey chrome + the band's own
  overflow markers only; no non-band art at x160-208.
- New surgery shape: pin the row2 cell-count source (ramwp write-watch on 0x06000080 at scene init
  f4550-4600 -> writer pc/lr + source; entry-loop count param r5 origin at 0x080041A2; rec[0x18]=5
  with the rec0[0x18]/rec1[0x00] overlap caution), patch 5->8, widen the plate face tile run
  (0x1280 authoring + DMA length), markers learn 8; glyph side unchanged (168c proof).

## Continuation (168g): rec[0x18] ruled out as the count; the count rides entry-loop param1

- rec[0x18]=5 is NOT the glyph-cell count: the composer bound `r6 = (rec[0x18] + 0xFF) >> 8` gives
  r6=1, not 5; rec[0x18] is the row bound per 168d. (168d's candidate #3 closed.)
- The count flows through the entry-loop param1: fn `0x08004158` prologue `0x415E` copies r1 -> r5.
  Its origin - the fn-0x4158 / wrapper-0x3474 caller that supplies param1=5 - is UNTRACED. This is
  the gating blocker for the surgery.
- 168b's "plate authoring loop" correction: `0x443C` is `ands r0,r7` in the DMA busy path - the
  0x1280 write is the DMA DAD, not authoring. Dead as an authoring-loop pin; the real writer (or
  the DMA length + source range) is what the widen must touch.
- Surgery shape unchanged but gated on the count source; the band-row source table/template are
  exclusive (168e), so the change is band-safe. Fit test GO stands.
- Dead leads added: rec[0x18] as glyph count; 0x43F8/0x443C region as plate authoring loop.

## Continuation (168h/168i): the count is a computed register (r4), not a literal; six fn4158 callers

- 168g's "no ROM literal 5" resolved: a BL-xref scan (Thumb-BL decoder verified exact) pins the
  cell-writer count = **r4, a computed row-width register**. All six fn-0x4158 callers
  (`0x3708/0x384C/0x3A88/0x3BAC/0x3CEC/0x3F0C`) do `adds r1, r4, #0` before the bl (fn4158 arg1 =
  count); r4 also scales the source/dest index (`r2 = [sp+0x94] + r4*[sp+0x9c]*2`). r4 is computed
  earlier in a large scene-builder fn (the 0x35E0-0x3708 region is text-layout/wrap logic; r4
  defined before 0x35E0).
- Open: which of the six callers is the name band (or whether the band goes via wrapper 0x3474 ->
  composer 0x41FC and fn4158 serves a different row); and where r4 derives 5 for the band.
- The probe report's (d) re-asserts the template-surgery shape; that remains SUPERSEDED by 168f
  (template feeds staging row1 only; the visible band is row2; template widen/zero is pixel-identical).
  The count lever is the caller-computed r4 (or the field r4 derives from), NOT the template.
- Plate face: authored by the composer at scene init (f4571), delivered to VRAM 0x1280 via the DMA
  blit loop 0x43F8-0x4452 (DAD offset [sp+0x50]=74, 74<<6=0x1280); source face bytes verbatim in
  the ROM chrome-record family 0x3DA340-0x3DA39F. Widen = widen the authoring loop + DMA length.

## Continuation (168j): fit double-measured GO; surgery shape settled as a code patch

- f6000 settled-scene re-verify on the COMMITTED build (`s16_zoom.py` 5x zoom + 8 px color grid)
  confirms the cell map end-to-end: plate x80-160 with 4 glyphs, grey right, divider y25, blue text
  y32+ - clear of the widen. Fit GO now stands on overlap analysis AND zoom/grid, not one measure.
- Surgery shape settled: a CODE PATCH, not a tilemap edit and not a ruling-44 repaint. Count-widen
  5->8 at the band caller's `r4`; plate face widens with it (composer authoring at f4571, DMA
  DAD [sp+0x50]=74 -> VRAM 0x1280, source range rec[0x16]); glyph side needs NO change (168c
  force-stack: 8 glyphs land, confirm completes, no reboot); markers learn 8 (covered-cell
  suppression vs on-plate decided in the surgery pass; cell-9 marker at x208 stays on grey).
- 168b correction: row2 reaches VRAM by BOTH CPU-store and DMA-blit paths (hit pc 0x42BE is the
  DMA busy-spin); surgery shape unchanged.
- The count-widen itself was NOT scratch-trialed (budget guard). Blockers: band-caller identity
  among the six fn4158 callers + the r4 derivation; both resolve with ONE runtime bp at fn4158
  entry printing r1/r4/lr (Thumb bp reports pc=bp+3, subtract 2).
- Template-widen explicitly DEAD - do not ship (consistent with 168f).

## Continuation (168k): fn 0x4158 falsified as the band writer - the 168h/i shape patched dead code

- `s17_r4pin.py` (runtime code bp, work/gfx/p168k/): fn 0x4158 fires **0 times** across the entire
  p166_4char route (arm=0, stop=6120). Decisive combined control in ONE run - composer bp 0x41FC
  AND fn4158 bp armed together, f4500-4650: composer hits 3x at scene init (f4570-4571,
  lr=0x08003474) while 0x4158 stays at 0. Harness proven live in the window -> the negative is
  airtight, not a missed/Thumb bp. Disasm (`s17_dis.py`): fn 0x4158 is a record-table accessor
  (stride 0x18), not the band's cell writer; its 6 BL callers (0x3708-0x3F0C) also never execute.
  => **Do not patch fn 0x4158**; the 168h/i "widen r4 at the band caller" shape is invalid.
- Composer data: scene init calls composer 0x41FC 3x via wrapper 0x3474 - idx0 band (r0=0x02005528,
  **r2=5**, template 0x37F004), idx1 chrome, idx2 empty; r0 walks the record table (+0x18 stride).
  rec[0x18]=5 already ruled out (168g); template falsified (168f) -> the 5-cell span source is
  still OPEN; the composer's **r2=5 argument** is the next candidate.
- Attribution correction: notes §168c/§168f attributed row2 to "the composer entry loop at
  0x080041A2" - an address inside the never-executing fn4158 range, so suspect. The real row2
  path must be re-derived (write-watch + composer disasm); hit pc 0x42BE (DMA busy-spin) is inside
  the live composer body.
- Dead leads 168k: fn4158 as band writer/surgery target; its 6 BL callers as band callers; the
  "widen fn4158 count 5->8" surgery shape.

## Continuation (168l): composer row loops don't produce the span; the real writer needs write-watch

- Full composer/wrapper disasm produced (`work/gfx/p168l/dis_composer.txt` + `dis_wrapper.txt`):
  the composer's row-loop bound yields r6=1 for the band (arg2=rec[0x18]=5 -> (5+0xFF)>>8), so
  NEITHER composer row loop produces the 5-cell display span. Template falsified (168f); fn4158
  dead (168k). The real 5-cell writer is still OPEN.
- Fit GO re-confirmed (step-2 checkpoint passed): map/face/markers as measured in 168a/168c/168j.
- Surgery shape re-confirmed with two framing corrections: NOT a tilemap edit (the band map is
  runtime-composed at scene init), NOT a ruling-44 repaint (face is code-authored). Widen = widen
  the live display-row cell count + face authoring/blit length; glyphs need no change; markers
  learn 8.
- Candidates for the next probe: (1) ramwp write-watch on row2 cells 0x06000080 stride 0x40 at
  scene init for the per-cell store pc + source pointer (ramwp GPR print masks &0xFFFFFF - pointer
  extraction needs a non-masked read or code bp); (2) the composer entry-loop region source (hit
  pc 0x42BE); (3) reinterpret rec[0x16]/rec[0x18] as the span source.
- Dead leads 168l: static-tilemap / ruling-44 framing; composer row loops as the span count.

## Continuation (168m): the static ROM 8-group cell run is NOT the display source; write-watch still owed

- New fact: the committed ROM already carries an **8-group `43 12 11 11` cell run at
  0x37F064-0x37F083** (vs the 5-group band template at 0x37F010) - a ready-made 8-cell layout
  candidate in the data, unconfirmed as display source. A 12-byte patch at 0x37F064 -> display
  **byte-identical** (md5 match): static ROM cell runs / template are NOT the display source.
- Fit GO re-confirmed (step-2 checkpoint passed); surgery shape unchanged (code-authoring widen;
  glyphs land 8; markers learn 8).
- Open blocker unchanged: the real 5-cell writer is not pinned. fn4158 dead (168k); template
  falsified (168f); composer row loops dead (168l); static runs dead (168m). The write-watch
  measurement (row2 store pc) has been deferred and is the next slice's FIRST action.
- Dead leads 168m: "edit/widen static ROM cell runs widens display".

## Continuation (168n): CPU write-watch retired - row2 is DMA-filled; DMA regs are the next lever

- ramwp CPU write-watch: row2 (32 wp), glyph cols (10 wp), staging rows (160 wp), armed f4400/
  f4550, run wide to f6120+ -> **0 hits on all four probes**; the f5500 shot confirms the scene
  was reached and the band drawn. So row2 is written by DMA (or otherwise not CPU-store-caught),
  not by CPU stores to the watched addresses. No positive control was run, so DMA-vs-watchpoint
  coverage is not separated. 168l candidate (1) retired AS-RUN.
- Feasibility probe declared complete: fit GO, surgery shape defined, surgery NOT
  implementation-ready - the live 5-cell writer pin is the surgery-pass gate.
- Dead leads 168n: ramwp CPU write-watch on row2/glyph-cols/staging as the writer-pin method.
- Next technique: read the DMA channel registers (0x040000D0+8*c: SAD/DAD/CNT/START) at the blit
  frames -> the row2 blit's source address -> watchpoint/trace THAT buffer (or dump a ROM SAD
  region) -> CPU writer + bound source of 5. Plus a positive control so a 0-hit is interpretable.

## Continuation (168o): DMA-reg poll retires - no blit exists; the 168n/168o negatives contradict

- `dma_src_probe.py` polls DMA0-3 per frame f4550-4620; `io_index_verify.py` VERIFIES the io.u8
  byte-offset indexing is correct (KEYINPUT 0x130 = 0x03FF exact; DISPCNT/BGCNT sane) - the DMA
  reads are genuine. Result: NO valid DMA blit to VRAM at scene init - all four channels carry the
  B8 30 io fill with invalid SAD (ch0 0xF6400000, ch1 0x04000000/0), start=0 every frame; the only
  start=1 is f4595 with invalid SAD/DAD (transient). The 168n "DMA blit" hypothesis is NOT
  confirmed - a real negative.
- Combined with 168n (CPU write-watch 0 hits, NO positive control): the two negatives contradict -
  row2 is displayed but neither CPU-store watch nor DMA blit is caught, so one is a harness
  artifact. Next: positive control on the known face-word store 0x60001280 (f4571, pc 0x443C) +
  static strh/str scan of the composer body + scroll-aware row derivation (which BG0 map row
  actually displays at screen y4-22).
- Dead leads 168o: DMA-reg polling as a writer-pin method.

## Continuation (168p): probe re-closed without the coverage checks; coordinator decodes the count source statically

- BandPlate-2 re-closed the probe (fit GO stands) WITHOUT running the three 168p checks (positive
  control, static strh scan, scroll-aware row derivation); added dead leads: text-tilemap dump at
  0x1C000/0x1C800/0x1D000/0x1D800 returns non-index values; 8bpp re-exploration superseded by the
  4bpp/0x1280 finding. Writer pin still open.
- Coordinator static decode (capstone, base ROM; artifacts work/gfx/p168/dis_composer.txt +
  dis_composer_tail.txt + dis_wrapper.txt):
  - Wrapper 0x3474: record table base 0x0200551C (EWRAM), stride 24; rec[0x16]/rec[0x18] read at
    0x3498/0x349A; idx = (arg0-0xc-base)/24 (div helper 0x805f25c).
  - Composer 0x41FC: sb = rec[0x18] (0x420A); OUTER per-cell loop 0x42EC/0x43AC iterates r5
    0..sb-1; first loop bound r6 = (rec[0x18]+0xFF)>>8 (0x424A) - explains "row loops give r6=1";
    DMA CNT = (rec[0x18]*64 - k*0x4000)>>1 | 0x80000000 (length scales with rec[0x18]); source rows
    built per outer iteration from arg2 + r5*64 (0x4306, 64 B each); DAD = 0x60000000 + k*0x4000 +
    (rec[0x16]+r5)*64. The whole band authoring scales with rec[0x18].
  - Therefore the count source is the EWRAM record field rec[0x18], runtime-built by the scene
    loader -> EWRAM CPU watchpoint is the pin method (the 168n VRAM blind spot does not apply).
- Dead leads unchanged; 168p checks not run by the agent (recorded as a process gap, not a fact).

## Next

168q: code bp 0x349A -> band record ptr + live rec[0x18]; ramwp on the record field/24 B from f4400
-> writer pc -> unmasked dump -> source of 5 + exclusivity + arg2 row-data nature; trial (ROM byte
or CR-2 cave widen, 8 source rows) ONLY if pinned; hard stop-if-unpinned budget.

## Continuation (168r): writer pinned live at 0x2B58; count rides the name length; single-frame poke does not stick; narrow pitch measured 10 px (8 chars fit the plate)

- Live writer pin (ramwp --addr 0x2005534 --from 4560, write watch): f4567 scene clear at
  0x2CFA-0x2D02 (strh zeros into +0x10..+0x18); f4568 writer fn 0x2B58 (bl at 0x0D52) writes
  rec[0x16]=r2 (0x2BB0) and rec[0x18]=[sp+0x14] (0x2BB2-0x2BB6) - a stack-passed length. Caller
  0x0D20-0x0D4E picks that length from {#3, r10, r2} by flags; the length therefore lives one level
  up in the name record. The writer re-runs per update, so rec[0x18] is re-written every frame.
- Live composer args (pcbreak 0x420E --step-from 4565): band invoke r1=1 (rec[0x16]), r2=5
  (rec[0x18]), r3=0x0837F004 (source rows), r9=5; sibling invokes r0/r4 = 0x02005540 / 0x02005558
  confirm the entry table 0x0200551C + idx*0x18.
- Visual falsification attempt FAILED TO FALSIFY (process fact): mgba_run --poke halfword 8 into
  0x2005534 after each commit (4852/5172/5292/5412), shots f6100 base vs poke = pixel-identical
  4-glyph band on the same 5-cell plate. The writer re-writes rec[0x18] every frame, so the poke
  is overwritten before the composer reads; the test proves only that the field does not persist
  one frame. The count wall stays open; pass 166's 5-glyphs-plus-markers band remains the only live
  evidence, and its raw seed likely never updated the name-record length.
- Blob layout dump 0x37F004-0x37F200: 64 B rows; row 0 cells 5-7 are flat fill (2222/1111);
  repeating 8 B (16 px) units; a ~52 B zero gap at 0x37F154-0x37F177 before the next art at
  0x37F178. No in-place room for a 3-cell widen; the widen plan stays dead.
- Narrow-pitch measurement (f6100 shot, vision): the 4 committed glyphs span ~40 px of the ~80 px
  plate = 10 px pitch; 8 half-width chars = 80 px = exactly the plate width. If the input cap lifts
  and the writer accepts length 8, the display geometry fits WITHOUT template widen (pass 149's
  half-width-narrow finding). The walls are the input cap and the writer+bios freeze at length > 5
  (pass 143/144), not the plate art.
- Dead leads 168r: DMA-reg span watch 0x40000B0:0x30 - the shim (pc 0x5EF00) writes stack addresses
  there every frame (old 04850485 -> new 03007Exx), drowning real DMA CNT writes; f4620 shots are
  pre-commit (empty plate) - band shots must be f >= 5600.

## Next

168s, two slices (<=2 slots): (1) freeze bisect continuation - the pass 143/144 writer+bios spin at
length 8: pin the exact spin bound with the writer pinned at 0x2B58, then the input-cap reland
(the dropped patches/nameentry_8char.tsv lineage) as ONE proof on a scratch ROM; (2) length-source
trace - [sp+0x14] at 0x0D4C back to the name-record field and the cap predicate, with a shot proof
that length 8 flows end-to-end at 10 px pitch; in-match/record row clips stay document-not-fix
(known limit e).

## Continuation (168s-B, CapTrace): cap gates are the input cmp's; the real cap is the dispatch blob's const-5; full stack renders 8 glyphs at 16 px + 3 spill; confirm at 8 reboots

- CapTrace (work/gfx/p168sB/REPORT.md): lifting the input gates (0x0801AA4E cmp#3->#7,
  0x0801AC82 cmp#3->#7, 0x0801AC8C cmp#4->#8; cap8_draft.tsv) lets commits 1-5 land but the
  FREEZE onset lands at count 5 (window f5531/f5540): the real cap is a const-5 churn in the
  dispatch-blob cycle head 0x082CEB9C (operand 0x082CEC34; stage-5 gates 0x082CEB3C-ish
  0x082CEC3C/C6C/C84/CB4 carry const 5) - NOT a drop; presses 6-8 never run. Timeline + RAM in
  the report, handed to FreezeBisect.
- gd stack (+ pass-162 fix): all 8 commits land (slot=8, seed 8 pairs) but display stays the base
  length (4 glyphs); scene alive f6500 - the picker never reads the committed count.
- full stack (+ creation force): 8 commits, 8 GLYPHS render at 16 px pitch (5 on the plate + 3
  spill past it); scene alive; SUCCESS-with-caveat. The 10 px narrow-pitch hope is FALSIFIED at
  the current pitch - 168r's vision measurement was wrong; the spill shot is authoritative.
- NEW WALL: OK-confirm on the 8-char state -> KONAMI boot splash (f6020-6040, pass-166 signature)
  + EWRAM reinit = reboot; base 4-char confirm is clean (room hub). Mechanism handed to
  FreezeBisect.
- Length chain: picker 0x08000D10-D38 keys [r6+0xd] flags -> {3, r10=1, 2, default-from-0x80047A4=4}
  -> [sp+0x18] -> writer 0x2B58 -> rec[0x18] = DISPLAYED cell count; the committed count lives at
  0x0200B144+0xF and is NOT read by the picker.
- Clip surfaces (limit e) unreachable with an 8-char name (confirm reboots); documented state stands.

## Continuation (168s-A, FreezeBisect): the "reboot" is a corrupt-display teardown, not a reset; state machine pinned; stall patch isolates it

- pcprobe: BIOS sleep (0x1f8) through the entire fade+splash window; NOT a CPU reset, NOT the
  writer+bios livelock. The splash tiles are a corrupted display state reached through a code path.
- Trigger table: 8 commits idle = stable (8 glyphs, 4 in plate); confirms without nav = no-op at
  every length on the force stack; fade+splash+FF-buffer need a confirm-family press AFTER cursor
  nav with the slot field at 7-8 (routes r_navc, type8).
- §12 correction: nav is NOT a precondition - at slot==8 the cap-8 block (0x1AC90-0x1AC98)
  auto-jumps the cursor to OK (row13/col5, live-confirmed in the f5950 struct), so ANY
  confirm-family press fires state7->8; the old "confirms without nav never fire" reading was an
  artifact of route_c8direct.txt having no confirm press. No-nav repro: route8ok.txt (8 commits +
  confirm @f6000) -> KONAMI splash f6400, struct 0x0200B144 zeroed. scratch_full.gba (p168sF) ==
  force.gba byte-identical (sha1 36bca247, 0 diffs/16 MiB).
- §13 addendum (168s-F2 in flight): band renderer EXONERATED - rec[0x18] clamps to 5 (composer
  sb=5), DMA CNT = 320 B = exactly the 5-row blob 0x37F004-0x37F144, NO overread (the
  step-2 "r5 to sb-1=7" overread is FALSIFIED); name buffer IS NUL-terminated at offset 16
  (entry memset 0x0200B164) - no-NUL theory dead; livelock 0x78E4 + composer outer loop dead.
  field2 (0x0200D1D4)=8 (slot) is the ONLY slot-dependent published value (field1=88 same for
  caps 4-7); corrupter = post-switch consumer of field2 or the full 16-byte name, not yet pinned;
  next probes: room-hub init scene id 0x0200B05C, readers of 0x0200D1D4, save-flush name copy.
- §14 addendum (168s-F3 in flight): room-hub RULED OUT (scene id 0x0E; init 0x0801E140 = constant
  memset_words(0x0200B4BC, 0, 5), no slot read). Slot field 0x0200D1D0/D4 has 0 literal refs -
  read via computed base 0x0200CFC8 + 0x208. Watchpoint caught the post-switch consumer: the
  object-list compare routine 0x08022020 reads field[index] straddling the switch (f6027 pre /
  f6038 post); not yet proven the sole corrupter. §14.5 next.
- §15 addendum (168s-F4): field region 0x0200D1D0 lifetime ENDS at the switch - per-frame writer
  0x08022CC8 rewrites stable values (field[2]=8 = slot), then pc 0x000770 (lr=0x0801907B) ZEROES
  the region at f6027 (write watchpoint, 185 hits). Ruled out this run: branch-target index
  overflow (control-flow only, §15.2); compare-handler DISABLE (§15.3: black/stall, not clean -
  the consumer is on the corrupting path but disabling is not the fix); room-hub init. Next pins:
  clearing pcs 0x000770/0x007458 via lr 0x0801907B/0x08021FA1; battery-save flush name copy;
  room-hub/handoff reader.
- §16 addendum (168s-F5, CLEAN STOP on the index family): index source pinned - compare routine
  walks an entry list (dispatch 0x08022430: [r5]=entry ptr, [r5+4]=limit; type=(word>>16)&0xff,
  index=word&0xffff, value=[entry+4]); all 5 handlers read field[index]. Static proof decisive:
  index is u16 -> read addr spans 0x0200D1D0-0x0202D1CE, ENTIRELY inside EWRAM -> the ldrsh @
  0x08022498 can NEVER fault for any index; handlers read + branch only (one fixed-offset flag
  strh [r7+0x22C]), no index-dependent write, no loop-on-index. => the slot==8 index divergence
  CANNOT be the crash cause; a clip-index fix would NOT stop the splash. Cap 8 needs the
  post-switch consumer fix, NOT an index fix. Proven no-exit stopper remains 0x1ACDC.
- §17 addendum (168s-F6): stride-12 name loop 0x08021220 RULED OUT - bound-clamped at 0x2133E
  (a0 68 -> 05 20) leaves the reboot unchanged; the loop runs pre-switch in state-8 finalize
  (call @0x1ACEA precedes the switch dispatch @0x1ACEE) and corruption is post-switch.
  nop1788c re-confirms §7 (NOP 0x1788C = black + 8 residual glyphs, soft-lock). The published-
  slot clamp (F6 spec steps 1-3: saturate the field[2] publish at writer 0x08022CC8's source)
  was NOT executed -> re-scoped as 168s-F7.
- §18 addendum (168s-F7, FINAL clean-stop): live struct-state watchpoint 0x0200B144:0x4 on
  route8ok confirms the teardown chain 2->5->6->7(fade)->8(finalize)->0(cleared); both the struct
  and the field region 0x0200D1D0 are wiped by pc 0x000770 at the scene switch. Two premise
  corrections: the seed-only repro (0x0200DFF8=0x8260x8 @f5950) does NOT crash - real commits +
  confirm are required; the composer is exonerated (rec[0x18] clamps to 5, §13). No clean-exit
  minimal patch exists: the corrupter is the post-switch consumer, not reducible to a single
  NOP-able instruction (any single chain NOP kills the switch). Proven stopper remains 0x1ACDC
  (no-exit stall). Verdict: ship cap<=7 + documented limitation, or consumer RE; stance to user.
- FF-buffer fill is a DMA teardown (CPU watchpoint 0x200DFF8:16 = 0 hits f5960-6100).
- State machine pinned 0x1A988-0x1AE10 THUMB, struct r5: state[0], tick[8], row[0xd], col[0xe],
  slot[0xf], buf[0x10]. Lifted slot cap lets slot reach 8 -> cursor auto-jump to OK (0x1AC90);
  OK press -> state 7 fade (0x1ACD2); tick>15 -> state 8 (0x1ACDE); state 8 = finalize chain
  bl 0x8009470 / bl 0x8021220 / bl 0x801788C (0x1ACE4-0x1ACEE) = the corrupting teardown + splash.
  The bound that diverges at 8: the lifted slot cap (0x1AC82/0x1AC8C cmp #7/#8, base #3/#4) plus
  the auto-jump-to-OK at slot==8 and the base-cap remnant in the blank-scan bound (cmp r2,#7,
  4 slots) at 0x1ADA4.
- Minimal stop (stall) patch: file offset 0x1ACDC (0x0801ACDC) bytes `09 d9` -> `0a e0` - makes
  the state7->8 transition unconditional-to-tail, so finalize/teardown never runs. Proof
  force_stall.gba + r_navc: f6400 buffer = 7x8260+0040 (no FF), rec[0x18]=5, shot
  shots_stall/force_stall_gba_f006040.png = black fade-end stall, no splash - intact buffer
  proves the teardown DMA never executed. Cost nil: nav-less confirms are no-ops on the force
  stack anyway; a real 8-char exit needs the finalize handoff wired + the 0x1ADA4 bound lifted.

## Next

## Continuation (168s-E, FreezeBisect): exit is clean at slot 4-7, corrupt ONLY at slot==8; the consumer is the post-switch handoff-packet reader; no minimal patch isolates it

- Chain bisect (forceE NOPs at 0x1ACE4/0x1ACEA/0x1ACEE): the switch needs ALL THREE calls; any
  single NOP = black stall, struct intact. No single callee is the corrupter.
- Threshold map: finalize clean at slot 4/5/6/7 (room hub), corrupt ONLY at slot==8 (struct
  zeroed + splash). Diverging bound = post-switch next-scene init / handoff-packet reader,
  bound <8; NOT the cap block. Pass-144 writer+bios livelock attribution dead for this stack.
- 0x8009470 + callees 0x805EE2C/40 = trivial save-pending flag setters; no global EWRAM name
  block (name only in scene buf 0x0200B154 + band row 0x0200DFF8, both cleared post-exit;
  storage = battery save via flag).
- Correction to 168s-A: the 16 B 0xFF band-row fill is NORMAL teardown (present on clean exits
  too); the discriminators are struct zeroing + display, not the FF.
- cap7 is NOT shippable: the 8th press fires early exit (letterboxed room hub at f5950,
  pre-confirm). The minimal safe stopper (0x1ACDC stall patch) remains proven; cap 8 must not
  ship without the consumer fix.
- Verdict: NO minimal patch makes slot==8 finalize exit clean (consumer is post-switch,
  un-isolable by NOP). Next-pass target (168s-F): 0x8021220 list-entry handoff-packet
  construction (template 0x082CEA60; type-6/7 handlers 0x082D364/0x082D2C8) + room-hub init
  name read.
- §11 addendum (second half): strcpy-bound DEAD LEAD - bounding the confirm-path name read
  (0x8017D8C -> bounded copy 0x60DA0 via trampoline 0x087F1F04, capstone-verified valid) in
  forceE_bound.gba leaves the reboot persisting => the corrupting consumer is the scene-ENTRY
  load path, not the crash path. pc_trace re-confirms no spin (BIOS sleep throughout; single
  brief finalize burst f6128-6137); stall patch re-verified byte-exact (0ae0 @0x1ACDC; cap
  block 0728/0828).

## Next

## Continuation (168s-C, CapTrace): pitch-10 PROVEN via runtime pokes; OAM x lever mapped; ROM patch candidates named

- Pitch lever: OAM slots 8-15 x = 0x4000|(89+16k) <- EWRAM table 0x02005FD8 <- IWRAM list
  0x03006EE8 <- table (value-preserving fixed point; fns 0x08005D80 / 0x0800617x). No single ROM
  constant (byte run 06005940 absent from ROM).
- Pitch-10 SUCCESS: 16 halfword pokes at f5900 (table+list B) => 8 glyphs at 10 px pitch; ink
  80..160 vs plate 81..159 (1 px AA kiss at both ends); persists f6000. Shots
  shots_pitch10/scratch_full_gba_f005950.png (+f006000). Control shots_full = 5 glyphs 16 px +
  spill.
- ROM pitch patch candidates (undrafted): code-cave transform at 0x08005E18, or stms
  0x08006208/0x08006214; x halfword = 0x4000|(79+10k), k=(r4-0x02005FD8)/8.
- Clips (limit e) unreachable with 8 chars; cap patch touches neither surface.

## Next

## Continuation (168s-C2, CapTrace): the 0x08006208 stms hook region is RULED OUT - boot bisect blanks on any executed instruction beyond the exact 6-byte {stm, ldm, bx} head; ROM re-land needs cave engineering

- 12-variant boot bisect at the 0x08006208 hook: only the exact {stm,ldm,bx} 6-byte head
  survives; every executed instruction beyond it blanks boot (IO diverges, no fault). Region
  ruled out (v7). Lever stays poke-proven; ROM re-land = cave engineering (168s-C3).
- REPORT sec 8 (work/gfx/p168sB/REPORT.md) carries the bisect table.

## 168s-C3 (CapTrace): 10 px pitch ROM-landed via cave - 8 glyphs @10.0px in the 80 px plate, booting, guard-transparent

- Hook: bl 0x08072628 at 0x08005E18 (replaces `20 60 61 60`) + 72-byte all-16-bit cave + pool
  0x02005FD8; 80 ROM diff bytes vs scratch_full. Builder: work/gfx/p168sC3/build_cave.py.
  Outside the ruled-out 0x08006208 region (v7 verdict holds).
- Proof (scratch_p10, route8cap): 8 glyphs at exactly 10.0 px, ink x84..159 fits plate 81..159,
  zero spill; f5550 shows 5@10px; no freeze/reboot on commits. Shots
  work/gfx/p168sC3/route8/scratch_p10_gba_f00{5550,5900,5950,6000}.png.
- Guard transparency: gd+cave 4-char band pixel-identical to gd (4@16px) - r4_gd10/ vs r4_gd/
  diff bbox None.
- Confirm-reboot reproduces unchanged on p10 (KONAMI splash f6100, ok10/) - the exit path is
  FreezeBisect's (168s-F3), not the pitch lever.
- Coordinator independent re-shoot (scratch_p10 + route8cap, f6000, WSL mgba): ink x81..159,
  column profile periodic at 10 with 8 glyph groups starting x83..153 - the 8-glyph-at-10px
  claim reproduces outside CapTrace's run.

## 168s-D-prep (CapTrace): integration.tsv - 15 rows/139 B, 5 sources; collisions resolved as intentional layering (decision 45)

- `work/gfx/p168sD/integration.tsv`: cap8 gate-lift 3x1B; dispatch 4 rows/7B (0x2CEC34-0x2CEDEF);
  creation-force 5 rows/47B (0x725BE-0x72627); C3 pitch-10 2 rows/80B (hook 0x5E18 + cave/pool
  0x72628 as one span row); stall 0x1ACDC optional-flagged. Old bytes re-verified vs scratch_base.
- Collisions: union-internal CLEAN (force-end 0x72628 = cave start, adjacent disjoint); text2
  region CLEAN (max row end 0x72674); 2 hits vs `nameentry_reorder_hook.tsv` row 0x725B8+68 =
  INTENTIONAL LAYERING (pass-160 CR-2 cave vs creation-force trampoline, same creator + tail-jump)
  -> decision 45: accept, integration rows apply last after every GFX_STAGES row.
- Lineage note: `patches/nameentry_8char.tsv` + `tests/test_nameentry_8char.py` were purged from
  the tree and never committed; the pass-143 draft lineage lives under `work/gfx/p143/` and is
  what `tests/test_gfx_nameentry8.py` reads.

## Next

F7 closed clean-stop (§18). 8-char stance to the user (ask sent 2026-12-15); wiring ready:
work/gfx/p168sD/integration.tsv, rows last (decision 45). On the answer: cap<=7 -> D applies the
cap7-variant gate bytes + cave/dispatch/force, no stall; keep hunting -> new slice on the
post-switch consumer (handoff-packet reader, battery-save flush copy); cap8+stall -> D with the
0x1ACDC stall row. In parallel: full retranslation wave 1 (decision 46) - docs/translator-brief.md,
batches b01-b10 under work/retrans/batches/ (3,738 rows); merge gates: textreview --check,
JP->EN uniqueness sweep, coordinator build + smoke.
