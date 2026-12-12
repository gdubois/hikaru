## Pass 140 (2026-12-12) - ERASE DATA family repaint and bottom-row repoint

User report after pass 139: the options panel still garbage - the ERASE DATA row kept
starburst/blob glyphs (the E/T/D/S slots and the space gap); pass 139 had fixed only the
R/A bottoms. Same mechanism as passes 138/139: the row's map cells point at charbase
slots whose art the v0.3 text pass never repainted (kana-era art still in place).

## Landing (patches/gfx_labels.tsv)
- Art: seven charbase tile rows at off 3942724-3942916 repainted to the family stroke
  pattern (the slots the row's T/D/S/space/E glyphs read), 64 hex chars each.
- Map: rows 3397744 (0x33D870 live) and 3396600 (0x33D3F8 duplicate): first 10 cells
  re-pointed to family tiles E=0x69 R=0x68 A=0x6b S=0x5a E=0x69 space=0x5c D=0x57
  A=0x6b T=0x54 A=0x6b; cells 10-15 (trailing, off the visible span) left as-is.
- Three length bugs caught mid-landing by tests/test_gfx_labels.py and build.py (the S art
  row and the space art row landed at 56 hex chars; the 3396600 repoint dropped two cells).
  Fixed before commit - the stage-shape gate does its job.

## Gates
- Build sha1 `8fd26e2ef7f03c4efcf40628c834d3ba8555e0e5`.
- 21-screen battery cross-check vs the pass-139 build: only `options_en.png` differs;
  the other 20 screens pixel-identical (loop over `work/qa/p140/shots_old` vs `shots_new`).
- Cold-boot shot frame 6100, route `tools/routes/options.txt`
  (`work/qa/p140/erase_family_f6100.png/Hikaru_no_Go__English__gba_f006100.png`) and the
  battery options shot both read with vision: RENAME / ERASE DATA / END legible, no
  starburst or block glyphs, underline bar and cursor balls intact.
- smoke green; check green after fixing the pass-139 entry heading (`#` -> `##`, caught by
  test_statussplit).