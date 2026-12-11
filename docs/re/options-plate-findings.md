# Options plate - defects on the 0.7.9-candidate build (2026-12-11)

Evidence: `build/Hikaru no Go (English).gba` sha1 `5d9db736…`, route `tools/routes/options.txt`,
frame 5900, shot `work/qa/opt_now/Hikaru_no_Go__English__gba_f005900.png`; 6x crop with
`sheet.py --crop 24,12,152,88 --zoom 6` (regenerate against any shot of this screen).

## Defects observed (vision read of the 6x crop, coordinator, 2026-12-11)

- **D1 RENAME last glyph.** Mask-verified (x94-134 y14-33 of the f5900 shot): the E renders
  with top bar (y17) and middle bar (y22-23) but NO bottom bar - y26-29 in cell x110-117 is
  stem only, so the word reads as the RENAMEF/RENAMI family. Pass 128 zeroed the tick cells
  (confirmed empty) and pass 129 restored the middle arm; the bottom bar was never restored.
  **Gate blind spot:** `options_rename_tick`'s box (118,23,10,9) covers only the zeroed tick
  area right of the word, so the predicate is GREEN on this defect (coordinator audit,
  2026-12-11). The gate must check the E glyph cell's bottom-bar ink, not the empty tick box;
  handed to ApexFix3 with the mask coordinates before it gates D1.
- **D2 ERASE DATA apexes + R/A fusion.** Both A apexes (the A of ERASE and the first A of DATA)
  render flat-topped; the R/A junction is a fused blob (the stray slash still present). This is
  the defect class the user raised six times; it is NOT fixed in this build. `options_apex`
  is correctly RED on it (apex ink [0,0,0]); `options_data_d` holds pass 125.
- **D3 underline lengths.** RENAME's cyan under-run is shorter than ERASE DATA's full-width run.
  Equal-length underlines (improvement 6) are not in the build; the OptionsArt per-row alignment
  that ships "in the meantime" does not equalise lengths.
## Encoding fact (settled this pass)

The word band is 8x8 4bpp chunky tiles, low nibble = left pixel (the house convention shared with
`atlas_codec`, `gfx_barwords`, `gfx_bandtext`). The 2bpp plane-major 16x8 model `gfx_nibbles`
shipped with read these rows as noise; retargeted in `ab0fc463` and re-pinned to row 3943716
(apex fragment index 1 at cols 6-7, rows 5-7). A single-nibble screen probe remains the authority
if the nibble order is ever doubted.

## Open work

- `ApexFix2` (in flight): single-nibble mapping probe on 3943716, marker sweep at y17-29 for the
  intact RENAME-A apex, slash bisect over 3942884/3942820/3943716; gates options_apex +
  options_data_d + options_rename_tick, then 8x vision.
- Tool gaps queued (freeze honoured while a subagent runs):
  - shape-level glyph gate: decode a stage cell with `gfx_nibbles` and diff it against the
    reference glyph bitmap, so a clipped apex fails without an emulator round-trip;
  - painter-vs-stage-bytes self-check: regenerate a row with its painter and diff against the
    committed TSV row, catching hand-edit drift and layer overwrites (the D2 class);
  - promote the `work/gfx/p30` cmp/overlay helpers into `tools/` once the probe concludes, per
    the keep-analysis-code ruling.

## ApexFix3 investigation (2026-12-11) - defects characterized, fix NOT landed

Budget handoff under the procedure's budget clause: `patches/gfx_labels.tsv` left untouched, no
scratch build run. Everything below is measured on the candidate f5900 shot plus the committed
TSV rows decoded with `gfx_nibbles` (4bpp chunky, low nibble = left; ink = index 1, dither =
2-9). Step 0 (painter-vs-bytes regeneration) was NOT run - see remaining step.

### Verified
- Build == TSV (compare31 build-sync, 0 mismatches) and T| == S| per cell: the word band is
  stage-editable through these rows; nothing paints over these glyphs at runtime.
- Gate state: `options_apex` RED (apex ink [0,0,0] at the y53 centre of all three A boxes),
  `options_data_d` GREEN, `options_rename_tick` GREEN - but the tick box (118,23,10,9) is the
  D1 blind spot above (it checks the empty area right of the word, not the E's bottom bar).
- Encoding re-confirmed by decode: `gfx_nibbles` reads the rows cleanly; no hand-rolled model.

### The glyph geometry - this is the blocker
Glyphs are NOT one-per-tile on an 8px grid. They are composed from 8x8 tiles placed at
sub-tile positions, and the two words sit at different vertical offsets inside their tile row:
- RENAME body y17-29; top tile row y16, glyph starts 1px into it.
- ERASE DATA body y53-65; top tile row y48, glyph starts 5px into it, and the body runs past
  the bottom tile row y56-63 - so a third tile row or a baseline shift is involved.
- Horizontally the final E of RENAME sits at screen x110-117 (coordinator mask), i.e. across
  the x104-111 / x112-119 tile seam. Adjacent glyphs' pixels touch, so a naive "tile = glyph"
  read merges them - the trap that made passes 119-127 mis-edit.
Consequence: every tile edit must be placed through the tile->screen map, which is still
unpinned. That is exactly what the single-nibble marker probe (`probe30.py` fill mode) pins;
it has not been run to conclusion.

### Reference + broken tile bitmaps (decoded, for the next agent)
- RENAME-A (intact reference): top x88 y16 = 3942308, bottom x88 y24 = 3943332. Pure ink, no
  dither, coherent glyph - use it as the apex source.
- ERASE-A top x80 y48 = 3943716 (broken): vertical bar cols 2-3 at y48-52, then ink jumps to
  cols 6-7 at y53-55 - no centred apex; the y53 gate row is empty at centre.
- ERASE-A bottom x80 y56 = 3942820 (broken): flat `####` block cols 2-5 at y56-58 (the
  "flat top"), legs y59-61, crossbar y62, legs y63.
- DATA-A2 top x144 y48 = 3943140: fully zeroed (a stray was cleared; the apex never redrawn).
- DATA-A1's feeding tile: not yet located - decode the x120-136 y48 neighbours.

### D1 (RENAME tail) specifics
Coordinator mask (x94-134 y14-33): the final E has top bar y17 + middle bar y22-23 but the
bottom bar is missing - y26-29 in the x110-117 column is stem only. Restore the bottom bar to
match the intact FIRST E's bottom row (x72 band), placed through the tile->screen map. The
`options_rename_tick` predicate must also be re-boxed onto the E glyph cell's bottom-bar ink,
or it stays green on a broken word.

### Exact remaining step
1. Run the single-nibble marker probe (`probe30.py` fill) on 3943716 to pin tile->screen for
   the ERASE-A apex row (which tile row / column feeds screen y53). Also settle whether the
   ERASE DATA band uses a third tile row (y64+) or a baseline shift.
2. With the map pinned, redraw the three A apex tiles (3943716, 3943140, DATA-A1 feeding tile)
   to the RENAME-A apex pattern at the correct vertical offset; restore the RENAME E bottom bar.
3. Bisect/kill the fused R/A slash (3942884 / 3942820 / 3943716).
4. Re-box `options_rename_tick` onto the E bottom bar; run gates options_apex + options_data_d
   + options_rename_tick on a scratch ROM (`mgba_run`), then 8x vision.
5. Before byte surgery, try step 0 (painter-vs-bytes): if `gfx_labelbands`-family regeneration
   of the ERASE DATA row yields intact apexes, fix the painter and regenerate instead.

D3 stays open: `underline-blit.md` verdict is hook-only (free-space cave consumed, tilemap
runtime-written); equal-length underlines are not reachable by TSV edits.
## Coordinator 8x vision on build 4d5a3dac (2026-12-11, pass 132 build)

Shots: options route f5900 (`work/qa/opt/Hikaru_no_Go__English__gba_f005900.png`), crops via
`sheet.py --zoom 8`: RENAME (56,12,72,26), ERASE DATA (50,44,164,30). On-screen verdicts:

- **D1 confirmed**: the final E of RENAME carries top + middle bars but no bottom bar
  (stem-only y26-29 columns), so the word reads "RENAM" + a bar-topped stem - the user's
  "RENAMI". Matches the mask fact above (bottom bar missing); nothing on screen contradicts it.
- **D2 confirmed, one correction**: the ERASE A (x80) has no centred apex - its top row is a
  bar-over-diagonal stub fused with the R remnant (reads "E⌐ASE"). The DATA A apexes (x127,
  x145) DO carry a visible apex at 8x, contra the user's "3 A chars clipped" (that report
  predates pass 129's redraw); the byte-level fact above (DATA-A2 top 3943140 zeroed) says
  otherwise - reconcile at the tile level before repainting: the gate's y53 centre-column ink
  and the visible apex disagree, so one of the two maps is off by a row.
- **D3 confirmed as shipped design**: teal under-word runs are word-width (RENAME ends ~x113,
  ERASE DATA ~x207); the blue/violet rows are equal full-width (the shipped hook stage).
  Equal-length teal is engine-blocked (cave consumed, band slot 140 is a grid tile,
  trampoline breaks boot - underline-blit.md close-out). The user's "same length as ERASE
  DATA" ruling is unmeetable by stage bytes; either accept JP-faithful word-width teal or
  reopen the hook with a verified cave.
- **Grid strays visible**: darker-than-plate vertical seams at ~x104 and ~x172 (ERASE crop)
  and ~x115 (RENAME crop); lighter ones elsewhere. Status line 100 rules grid edges
  stage-unreachable (BG1 runtime-written) - re-verify against the pass-105 decode before
  spending a pass on them.

## Tool verdict (answer to "is there a need to fix or enhance a tool?")

Yes - three, all queued above, now with on-screen proof of the gap:

1. **Shape-level glyph gate** (highest value): every shipped predicate counts ink in a box;
   a word whose last glyph lost its bottom bar ("RENAMI") passes all three options gates.
   A gate that diffs each glyph cell against the painter's own render (cell map:
   `tools/gfx_cellmap.py`) fails at commit time. This is the class of bug the user has
   reported six times; box-counting cannot see it.
2. **Painter-vs-stage-bytes self-check**: the D2 breakage is byte-level (speck-clears,
   zeroed tiles), i.e. stage bytes drifted from the painter. A regeneration-diff check
   (painter render vs TSV rows) flags drift before a build.
3. **Promote the p30 cmp/overlay helpers** out of `work/gfx/p30` into `tools/` so the
   next strip reuses them instead of re-deriving (status standing rule: keep analysis code).

## Pass 133 (2026-12-11): the marker cellmap is partial and internally inconsistent - no surgery

Resuming the user's three-step pipeline (status Resume-here), this pass attempted its step 2
(pin the tile->screen map) with `tools/gfx_cellmap.py` marker tagging on a scratch ROM, then
decoded the RENAME / ERASE DATA tiles (`work/gfx/p133/decode.py`) to characterise D1/D2. No
fix landed.

### What was measured
- Pinned map `work/gfx/p133/cells.tsv` (41 cells, `x<TAB>y<TAB>off`). Cell rows present: y23
  (RENAME bottom), y47 / y55 / y63 (ERASE DATA). RENAME's glyph tops (cell row y15, glyph
  y17-22) are absent.
- Tile decode (build vs JP base): the tiles feeding RENAME's last-E bottom bar - 0x3c2c00
  (x104-111) and 0x3c2c20 (x112-119) - are EMPTY in the build; the JP base carries ink there.
  That confirms D1's mechanism: the bottom bar was zero-cleared (pass-128 lineage) and never
  restored. The intact R-E-N-A-M sit in 0x3c2b40-0x3c2be0.

### Why the map is not trustworthy
- Tile sharing across words: 0x3c2c00, 0x3c2c20 and 0x3c2be0 are EACH claimed by two rows -
  RENAME's bottom (y23, x104/112/96) and ERASE DATA's top (y47, x112/96/136). One 8x8 tile
  cannot be one word's bottom bar and another word's top at once; the shared tiles decode
  empty, so whichever row they truly feed, the other row's attribution is wrong. The marker
  detection is misattributing.
- Row y15 is missing entirely, so `gfx_bandtext.py --text` (aborts unless every ink pixel has a
  mapped cell, gfx_bandtext.py:129-136) cannot run on this map.
- Format: cells.tsv emits `x<TAB>y<TAB>off`; `gfx_bandtext.py --tiles-map` parses
  `off<TAB>x<TAB>y` - columns would need reordering before the painter reads it.

### Disposition
- No pixel surgery: through a partial, self-contradicting map that is guesswork, and the
  regression record (six user reports, passes 125-132) makes a speculative edit worse than the
  cosmetic defect.
- The pipeline's step 2 pins the map from the LIVE game at the options frame (`tools/sentinel.py`
  / an `mgba_warp.py` snapshot) precisely because inferred attribution is what produced the
  y48-vs-y53 confusion; marker tagging is inferred attribution. Reconciling with - or switching
  to - that runtime source is the next step, then step 3 (painter re-render, 4bpp encode, stage
  TSV + preview PNG), then the vision/gates/battery chain. D3 stays engine-blocked.
