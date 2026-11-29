## Pass 84 (2026-11-29): The odd-x raster was never broken - the painter needs the reverted image

Pass 82 left the 3 px READY centring unshipped behind an Open bug: it claimed
`tools/gfx_atlas_text.py`'s raster stopped being the stage contract at an odd line x (317 bytes of
`0x11` where the test's painter writes `0x01`, first at `0x3CB264`). **The diagnosis was inverted.**
The tool and `tests/test_gfx_linkmsg.py`'s painter call the same `canvas`/`load_map`/`roles`/
`tile_for`/`enc`; at `--line 68,63` their output is byte-identical - the probe pair at
`work/gfx/p84/{pre.x63.gba,cli-on-undone.gba}` diff 0 bytes. What differed was the **input ROM**:
`roles()` reads the ink and outline palette indices *out of the ROM it is handed*. The tool's own
header example runs it on the lettered image, so the atlas tiles it samples are already English
lettering and the indices it resolves are wrong. The test never shows this because it undoes every
stage row before painting.

- New tool `tools/gfx_stage_revert.py ROM --tsv T [--tsv T]... --out F`: put every row's OLD column
  back, i.e. make the image the stage starts from. That is the input both the painter and
  `gfx_diff2tsv.py --base` need.
- The READY line moved x60 -> x63 (rule 16: ink centre x119 = the JP kanji 対話の準備's own centre)
  and landed: `patches/gfx_linkstartable.tsv` re-derived by revert -> paint -> diff2tsv, 80 rows /
  1,210 bytes (was 77 rows; the shifted glyph columns leave differently-shaped runs).
- New gate: `tests/test_gfx_linkmsg.py::test_the_rows_are_the_tools_output_on_the_reverted_image` -
  revert the eight link TSVs, run the CLI per record with the table's own lines, demand the shipped
  tiles. A hand-moved row (the class of bug that cost two rebuilds in pass 82) now fails here.
- On-screen: poke `poke_n9.tsv` + `tools/routes/multiplayer.txt` f7970 ->
  `pillalign.py work/gfx/p84/n9_gba_f007970.png docs/qa/pillboxes.tsv --only pl_LINKSTARTABLE` =
  **h-margins 7/8, delta 1, ok** (was 4/11, delta -7). Both link captions are now rows in the table
  (`pl_LINKSETUP` 40,48 160x48 unchanged bytes; its 28/27 measurement stands from pass 82's n8 shot).
  `grep -c pl_ docs/qa/pillboxes.tsv` covers every redrawn surface or documents the exception.
- Build `993e06433a8439a4c5c1d1e68e2b872010c79b0d` (crc32 `389798CF`), free ROM `0x7fc78b`.
  `tools/check.py` 232 passed / 1 skipped. 19-screen battery green with JP|EN pairs, kana gate green
  (19 shots, counts match), `tools/smoke.py` ok.
- Addendum re-cut on the new image: `dist/hikago_en_gfx_addendum.bps` 69,484 B, base
  `work/qa/addendum/v03.gba` (crc32 `8EC93109`) -> result crc32 `389798CF`, self-verified. Notes
  `dist/notes-v0.4.2.md` corrected: the addendum's base is the **upstream v0.3 text output image**, not the
  JP dump - the wrong base also self-verifies and produces a 219,553 B patch under the same name.
- Published with the user's go-ahead: GitHub releases `v0.4.2-gfx-addendum` (game 1, this asset) and
  `v0.2-alpha` (game 2, `Hikaru-no-Go-2-English.bps` 356,271 B -> crc32 `12477BBA`). No ROM image
  uploaded.
