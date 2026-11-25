## Pass 48 (2026-11-24): handicap pad title lettered
- Tool/stage: three label rows added to `tools/gfx_matchlabels.py` -> `patches/gfx_matchlabels.tsv`
  (63 label rows + 1 position row, was 59 + 1); every pre-existing row is byte-identical, and the test
  now re-verifies all 63 `old` spans against the JP ROM.
- Wording is ruling 25: `HANDICAP` over `SETUP` in the contiguous 64x16 run `0x4EB8D4+0x200`
  (47 px and 29 px of the 64 px canvas; two 7 px lines with a 2 px gap = exactly the 16 rows), and the
  two byte-identical 16x16 定 copies `0x4EB854+0x80` / `0x4EBAFC+0x80` blanked whole. `HANDICAP
  SETTING` on one line is 94 px > 64, and stacked `SETTING` would fit but breaks 設定 -> `SETUP`
  (glossary line 62), which `AUTO SETUP` / `GAME SETUP` / `BEGINNER SETUP` already follow. The third
  定 twin `0x4F2E1C` is never DMA'd at (143,71) in any dumped frame, so it stays Japanese.
- `一` `0x4E8004+0x100` -> `1`: head of the digit family (`0x4E8204 + n*0x200`), pinned by stride +
  decode only. There is no 1-stone handicap, so the canvas is never DMA'd and the paint is
  **unverifiable on screen** - said in the row comment and in the new index row `gfx.match.hcapone`.
- Bug found on the way: the title record's second block has to start at tile **8** (a 4x2-tile cell is
  8 tiles). With `4` the two blocks share tile indices, `tile_xy` overwrites them silently, and the
  paint lands scrambled with JP ink left in the (79,71) cell - coarse pixel-extent checks passed on
  that state; the screenshot and the OBJ VRAM tile decode did not. The rule is now in the record comment.
- Verification, build-free: `gfx_matchlabels.py "rom/Hikaru no Go (Japan).gba" --scratch
  work/gfx/p48/scratch.gba`; `gfx_blocksheet` read-backs in `work/gfx/p48/` (定 band all index 0 with
  the title tiles after it intact, the `1` with the `STONES` run beside it intact) - the p43 palette
  dumps are 1023 bytes, so `--pal/--bank` renders shifted hues on these canvases and only proves shape,
  gotcha line in `docs/skill-gotchas.md`. On screen: `match_hcapmap.txt --frames 23520
  --shot 22260,23520 --dump vramfull` -> VRAM 0x11D00 == scratch 0x4EB8D4 with all 16 tiles 1:1 and the
  0x11C80 cell all index 0; `work/gfx/p48/cmp_title_fix.png` is the JP-vs-EN pair against
  `work/gfx/p43/hcap/h2_f23520.png`. Ring route `match_ring.txt` f015880/f016600: all 16 English title
  tiles resident, and no tile of the JP 手合割 art or of any 定 copy anywhere in OBJ VRAM.
- Index: `gfx.match.hcaptitle` flipped to `painted` (ranges `0x4EB854+0x80`, `0x4EB8D4+0x200`,
  `0x4EBAFC+0x80`), new `gfx.match.hcapone` painted, `gfx.match.deadtwins` no longer claims 0x4E8004;
  `tools/textindex.py --check` clean, `docs/text-index.md` regenerated.
  `tests/test_gfx_matchlabels.py`: row count 64, every `old` byte-verified vs the JP ROM, ring-row list
  extended to the title and both 定 copies, and the 定 twins asserted equal in the JP ROM.
- Ink observation (not changed): these rows use the family pair body 15 / edge 8; measured on this
  frame that is a dark purple (90,16,148) body on a light cyan (222,255,247) rim - what the shipped
  BOARD / COLOR / KOMI / EFFECTS titles already look like, and the inverse of the JP kanji bevel.
  Flagged in ruling 25 for a separate global call.
- Not run: `build.py`, `build/`, `tools/qa_shots.py`, `tools/audit.py`, git.

