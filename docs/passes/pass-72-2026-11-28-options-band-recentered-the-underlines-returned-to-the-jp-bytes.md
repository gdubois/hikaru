## Pass 72 (2026-11-28): options band recentered; the underlines returned to the JP bytes

### Scope
User report: the options panel (RENAME / ERASE DATA / END) looked ugly - words misaligned over
their underline bars and the bars jagged "where the Japanese text over the lines was removed".
Reproduced on the current build via `tools/routes/options.txt` f5050-f5300.

### What was wrong (pass-8 art, `patches/gfx_labels.tsv` 0x3C2044-0x3C2F84 band)
1. Eight stage rows modified the underline bar cells, eating their tops (the pass-8 clear box
   spanned the bar rows and the shift search "dodged holes" by sliding the line off-centre).
2. The word boxes (`56:15:96:21` etc) were not centred on the bars: bar spans measure
   RENAME x60-126 (y32-34), ERASE DATA x60-203 (y67-70), END x60-94 (y103-106) from the JP
   screenshot, so centring in the old boxes offset the words by 3-11 px.

### Fix (same painter, honest geometry)
- Bar-feeding blocks (the stage rows whose `atlasmap` bbox lies wholly inside the bar rows) are
  dropped from the stage: the JP bar bytes survive byte-identical. Kanji bleed that sat ON the
  bar was already cleared by the neighbouring glyph blocks, so the bars read clean.
- The 21 other non-glyph stage rows stay exactly as pass-8 shipped (that is what removes the
  kanji; the kanji art also lives in runtime-sheet tiles pass-8 mapped - re-clearing from raw
  JP bytes with the `--shot` protection does NOT reproduce it, and window-wide zeroing shows
  the plate grid, not the kanji: the label art is staged as a verbatim copy (VRAM 0xC0BF+)
  and runtime-blitted at sub-tile offsets, so tilemap-style pinning (bgmap, palette-match)
  fails and must not be retried).
- `tools/gfx_labelbands.py` re-typeset from the base with boxes centred on the bar spans:
  RENAME `56:15:72:17`, ERASE DATA `56:51:152:16`, END `60:87:32:16`, `--tiles-from` a fresh
  atlasmap sweep of the CURRENT build (`--shot 5300`, tile cells = where EN ink draws now),
  DotGothic16 16 px tracking 1, `--fg 1`. Merged rows keep `old_hex` = base bytes so the
  build drift assert stays honest; 89 band rows now (was 96).
- The clear-only pass must give `--tile OFF:X:Y` the TRUE screen origin: with `OFF:0:0` every
  crop lands outside the box and the pass silently rewrites nothing.

### Verification
- JP-vs-EN battery row `options` now 2504 px (was 2457), changes still confined to the three
  label bands; bar rows differ from JP only where kanji strokes used to bleed onto the bar.
- Zoom pairs in `work/qa/p72/final_zoom2.png`: words centred, bars continuous, no specks on
  RENAME; the ERASE left-flank grey seam is pass-8 flattening, unchanged.
- `tools/check.py` 167 passed / 6 skipped; `tools/smoke.py` clean; `build.py` green, free space
  `0x7fc78b` unchanged. New build sha1 `bc0fc1de009310aab59ff36a68ad8cad265daa0e`.
- `dist/hikago_en_gfx_addendum.bps` rebuilt from `work/qa/addendum/v03.gba`, self-verified,
  69,424 B (was 69,483). NOT published - release stays on request.

### Gotchas for the next art pass
- `atlasmap`/`sentinel` bboxes pin fully-visible cells exactly; kanji cells come back partial
  and their snapped origins can be off by up to 7 px - they are only usable as SELECTION hints,
  and the clear list must also cover band-window blocks the old stage never touched.
- OBJ-bank palettes read `(v5*255+16)>>5` in mGBA shots: compare 5-bit to 5-bit, never re-expand.
