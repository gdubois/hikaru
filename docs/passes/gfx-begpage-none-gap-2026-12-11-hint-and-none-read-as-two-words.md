## Gfx begpage NONE gap (2026-12-11): HINT and NONE read as two words

The 初心者設定 page's value row draws HINT and NONE centred in two adjacent 32 px OBJ
canvases (ヒント `0x4F0C2C`, box (2,94) 32x64; 無 `0x4F122C`, box (27,99) 32x16). Decoding
the shipped stage art (`tools/gfx_begpage.py` block output, ink = body + its 1 px outline):
HINT ends at screen x29 and NONE begins at screen x30 - **zero blank columns**, the two
outlines touch, and the pair reads as the single word "HINTNONE" (21-screen sweep finding 2).

Fix, art-only in `tools/gfx_begpage.py`: give NONE an explicit draw box `(9,0,31,15)` in
place of the whole-canvas default, pushing its glyphs right so the word starts clear of HINT.
NONE is 23 px wide in a 32 px cell, so it still fits (ink lands at canvas x9-31); its end
outlines clip at the cell edge, invisible at this size. Regenerated `patches/gfx_begpage.tsv`
- only the 無 row (ROM 5181996 / `0x4F122C`) changes; offset and span are untouched, so
textindex's byte-range cross-check still agrees.

Proof: the decode now puts HINT ink at screen x5-29 and NONE at x36-58 - **6 blank px**
between; a 4x vision read of the scratch-build `beg_page` shot
(`work/gfx/card/beg_scratch` f14000, route `tools/routes/beg_page.txt`) reads
"HINT NONE" as two words.

Checks: `tests/test_gfx_begpage.py` pins `patches/gfx_begpage.tsv` to the painter and passes.
`tools/check.py` runs green except two coordinator-gated tests:
`test_no_stage_row_matches_neither_side_of_the_built_rom` on offset `0x4f122c` (the built ROM
still holds the previous NONE art and must be rebuilt with this TSV) and `test_statussplit`
(listing these passes in `docs/status.md` is coordinator-owned). No other test is affected.