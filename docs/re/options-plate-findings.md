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