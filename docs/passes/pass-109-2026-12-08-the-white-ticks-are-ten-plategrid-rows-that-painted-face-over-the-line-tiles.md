## Pass 109 (2026-12-08): the white ticks are ten plategrid rows that painted face over the line tiles

The open observation after v0.7.2 - white ticks on some board-grid line segments
(match setup / komi / hcap, and the same tiles on the options grid) - was closed as a
stage misfire, not original art.

## Cause
The tick pixels trace to char block `0x2B80` (screen px ~(118,33)), which vramfind maps to
JP ROM `0x5EB440` - inside the plate sheet. No gfx stage offset list showed it until the
TSV was scanned by offset: `patches/gfx_plategrid.tsv` row `6206528` has `old` = the JP
line-tile bytes (the `34 31` signature pair at the row ends) and `new` = face bytes that
drop the signature. Pass 88's per-tile "stray ink becomes tile face" recipe misfired on
ten line tiles of the sheet (`0x5EABC0, 0x5EAC40, 0x5EAD00, 0x5EB3C0, 0x5EB440, 0x5EB500,
0x5EBBC0, 0x5EBC40, 0x5EBD00, 0x5EBD80`): `old` = JP line bytes, `new` = face bytes with
the signature gone. Classification (a): our stage wrote the tick pixels. (Not (b)/(c):
the palette RAM is byte-identical JP vs EN at f11200, and the char block itself differs.)

## Fix
Deleted the ten misfire rows from `patches/gfx_plategrid.tsv` (127 -> 117). Deletion, not
`new`:=`old`: a no-op row would fail `test_no_stage_row_matches_neither_side_of_the_built_rom`
against the pre-rebuild ROM. `tools/gfx_rowscan.py` keeps the scan and gates the stage:
it exits non-zero while any row drops the line signature from a JP line tile.

## Proof (scratch `work/gfx/p109/sb4`, shots under `work/gfx/p109/`)
- match_setup f11200, komi f18060, hcap f23520: scratch-vs-current diff = exactly the
  167 tick px (bbox x96-143 y24-47) on all three screens; scratch-vs-JP fixes all 167 and
  breaks 0 (`sh_sb4_*` vs `sh_cur_*`/`sh_jp4_*`; crops `cmp_board6.png` JP | current | scratch).
- options f5310: the same ten tiles feed the options grid, so the corrupted white line
  segments there are restored to JP's dark lines too (`opt_triple.png` JP | current |
  scratch; grid-region diff vs JP drops 796 -> 685 px). Pass 108's stray fix is untouched:
  the four handed-over rows live in `patches/gfx_gridlines.tsv`, which this pass does not
  change, and the scratch options shot shows no strays.
- `tools/gfx_rowscan.py` on the trimmed TSV: 0 misfires.