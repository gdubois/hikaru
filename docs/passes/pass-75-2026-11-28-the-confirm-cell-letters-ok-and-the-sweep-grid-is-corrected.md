## Pass 75 (2026-11-28): the confirm cell letters OK and the sweep grid is corrected

### Scope
The confirm cell on the A-Z name keypad was the last visible JP string outside the kept-JP
ruling. Pass 71 shipped the plate drop there but left `決定` alone, believing its tiles were
double-drawn and that lettering them would ghost - an "engine-side art swap" problem
(`docs/re/name-entry.md`, pass-71 entry, `work/qa/p71/ok_cell.png`).

### What the probe found
- The live row art is the HG-04 record at `0x3E9044`; its payload grid is `0x3E9054 + 0x20k`
  (header + 16, block = 0x20 = one 8x8 4bpp tile). Swept *on that grid*
  (`tools/mgba_sweep.py work/qa/p75/pre_pd.gba --route tools/routes/name_entry.txt --shot 4600
  --from 0x3E9054 --to 0x3E96A0 --step 0x20 --set 0xFF` -> `work/qa/p75/sweepA.log`, 51 windows):
  **every window maps exactly one 8x8 screen cell**. y144-151 runs `0x3E9674`(x0) ->
  `0x3E9314`(x232) descending, y152-159 runs `0x3E92F4` -> `0x3E9074`.
- The `決定` glyph is therefore eight single-drawn tiles: `0x3E9374/54/34/14`
  (x208/216/224/232, y144-151) + `0x3E90D4/B4/94/74` (same x, y152-159). A plain tile edit;
  no engine art swap was ever needed.
- Pass 71's sweep ran at `0x3E9040 + 0x20k` - `0x14` off the payload grid - so each window
  straddled two tiles and each half showed up in two cells: that is the "glyph at y144-151 AND
  y148-155" ghost. The "double-drawn" observation itself came from pass 12 measuring the
  *kana-mode* record, whose grid really is `addr % 32 == 0x14` (`docs/re/graphics.md`);
  it was inherited onto the wrong record.
- Consequence still open: pass 71's `LABELS`/`CHROME` windows (`0x3E90E0`, `0x3E2BF4` + `0x20k`)
  remain off-grid, so the three blanked plates read half-blanked - a light band with stray
  dashes across x112-205 / y128-143 of the shipped button row (`work/qa/p75/battery_row.png`).
  Re-derive on the grids above; not done this pass.

### Shipped
- `tools/gfx_platedrop.py`: `CONFIRM` (those 8 tile origins) + `paint_ok()` - house 5x7 `OK`
  scaled 2x = 22x14 px at x213-234 / y145-158, ink idx 15 (the JP glyph's brightest index);
  the tiles blank to their face index first. The diff emitter iterates a deduped byte set,
  because the `LABELS` window at `0x3E90E0` straddles the glyph tile `0x3E90D4`.
- `patches/gfx_platedrop.tsv` regenerated from the *unstaged* stage
  (`tools/gfx_unstage.py patches/gfx_platedrop.tsv work/qa/p75/pre_pd.gba`): 1020 B in 161
  runs, was 122 rows.
- `docs/text-index.tsv` row `gfx.namebuttons`: en/box/ranges/notes updated - ranges now
  `0x3E2814+0x40,0x3E2BF4+0x260,0x3E9074+0x46C` (the old `0x3E90E0+0x400` covered the wrong
  span). `tools/textindex.py --md` regenerated, `--check` green.
- `docs/re/name-entry.md` §"Ruling 36 art" rewritten with the finding and the open bug.

### Gates
- `tests/test_gfx_platedrop.py`: `CONFIRM` added to the coverage check; new
  `test_confirm_cell_reads_ok` applies the table to the base dump and decodes the 8 tiles -
  120 ink px (= 30 glyph px x 4), ink bbox `(5,1)-(26,14)` inside the 32x16 box, and no index
  outside {0,15} left (catches ghosted JP ink). 3 passed.
- Build `94b7821334417351878f95014cd821e156b545fd`: `tools/smoke.py` clean (KONAMI splash,
  f540). Cold shots `work/qa/p75/ok_row.png` (f4600) and `ok_pair.png` (f5300 warn, and the
  cursor parked on the cell via `--poke 6000:0x0200B150:0x00050d00` at f6400 - the yellow
  cursor box crosses the label's bottom row, `OK` still reads).
- Battery rows re-shot on that build: `name_entry` DIFF 11845 px (was 11648), `name_warn`
  DIFF 11323 px (was 11142) against the `8b40f361` run - both move by design.
- `tools/check.py`: 181 passed, 6 skipped; `jp_left.py --sjis --gba-ptrs` on the new build:
  0 Japanese runs, 0 bytes.

### Gotcha
`docs/skill-gotchas.md`: zeroing-window sweeps must step on the container's block grid
(record header + 16, stride = block size); off-grid windows cut two tiles in half and fake
double-drawn art.
