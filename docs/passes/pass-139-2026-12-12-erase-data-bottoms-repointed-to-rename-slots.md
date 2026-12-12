# Pass 139 (2026-12-12) — ERASE DATA bottoms re-pointed to the RENAME slots

User report after v0.7.9: the options plate ERASE DATA row rendered starburst/blob
glyphs under R and the A's. Vision read of a cold-boot options shot
(`work/qa/p139/fix6100.png`, frame 6100, route `tools/routes/options.txt`) pinned the
defect to the **bottom** cells only: cols 9 (R), 10 (A), 15 (A), 17 (A) of the r07 row;
the tops and the rest of the row were clean.

## Verdict
The options panel's ERASE DATA text row is a runtime-written BG1 tilemap built from
row-copy blobs (docs/re/tilemap-writer.md). The bottom-row table at `0x33D870` (live,
paired with top-row `0x33D834`) carried broken tile indices for those four cells
(`0x5c`/`0x5b`/`0x56`/`0x54`); the RENAME row's known-good bottom slots are
R=`0x68`, A=`0x6b`. Same mechanism as the pass 138 DATA-A1 apex fix (`0x33D844`).
The unused duplicate table at `0x33D3F8` was patched identically (harmless if unused,
correct if a second row ever reads it).

## Landing
- `patches/gfx_labels.tsv`: rows `3397744` (0x33D870) and `3396600` (0x33D3F8),
  32-byte rows (the stage-shape test requires `% 32 == 0`; first attempt at 20-byte
  rows failed `tests/test_gfx_labels.py::test_table_shape`), four u16 cells each
  re-pointed, palette high byte `0x50` preserved.
- `docs/text-index.tsv`: `gfx.options.tilemap.erb-bots`, ranges `0x33D870+0x20,0x33D3F8+0x20`;
  md regenerated with `tools/textindex.py --md`. The commit also carried the pass-138
  `data-a1` catalogue line, which was staged but never committed.
- Commits `4e8fda4` (stage rows) and `d899e5f` (catalogue lines).

## Gates
Build sha1 `c9e03679b566c9bba089788c474640fe6cbb3515` (identical sha as the pre-32-byte
attempt: the extended rows write the same values plus unchanged neighbours).

Cross-check for the duplicate-table patch (user ask 2026-12-12): built a variant with the
`3396600` row reverted and re-ran all 21 battery routes; every screen pixel-identical to the
shipped build, so `0x33D3F8` feeds no routed screen and the extra patch is neutral there.
Variant sha `e76eb15d…`; TSV restored and build sha back to `c9e03679…` afterwards.
check 403 passed / 8 skipped; battery 21 screens (options DIFF row = EN≠JP text, as always);
smoke green. Cold-boot shot and the battery options shot both read with vision:
ERASE DATA legible, RENAME/END untouched, underline bar unchanged.