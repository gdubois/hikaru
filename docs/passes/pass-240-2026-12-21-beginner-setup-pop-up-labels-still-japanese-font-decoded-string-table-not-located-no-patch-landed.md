## Pass 240 (2026-12-21): beginner setup pop-up labels still Japanese - font decoded, string table NOT located, no patch landed

Slice: coordinator + subagent `PopupStringHunt` (28 min, budget exhausted). Result:
**investigation only; nothing landed. The pop-up stays Japanese on the EN build. Do not
treat it as fixed.** Build e371fd61 unchanged; check.py 682 passed; vision gate 85/85
(pass 239). This entry is the resume state for a fresh-session continuation.

### The bug (vision-proved, EN build, `tools/routes/beg_hint.txt` frame 13850)
Cycling a value with L/R on the beginner setup page flashes a transient (~1-2 s) pop-up
in the board centre. For HINT it renders Japanese `ヒント数 選択` (cyan, ~7 px ink,
8x8 glyphs, x 81-141 / y 102-120 in 256-space). The GAME pad title `GAME SETUP`
(purple, same region in frame 13460) is OBJ art already painted by `gfx_matchlabels`
- a different surface, already English. The pop-up is BG tilemap text, not in
`text/script.tsv` (Shift-JIS `ヒント` / `選択` absent from the ROM entirely).

### Font decoded (verified, reusable)
- Font table at ROM file offset `0x3EA054`, 4bpp, 8x8 glyphs stored as **left/right
  halves**: glyph `g` uses tile `2g` (right half - bytes 2-3 of each row) and tile
  `2g+1` (left half - bytes 0-1). ~498 glyphs (first all-zero tile 996).
- ASCII mapping: **glyph index = ASCII code - 33** (tiles 64/65 = `A`). Kana/kanji
  follow ASCII in the same table. English pop-up strings are therefore plain ASCII
  bytes once the string table is found - no new font work needed.
- Render helper pattern (left/right halves) is inline in `work/gfx/p240/` renders
  (`font_halves.png`, `font_glyphs0_31.png`); promote to `tools/` when the patch lands.

### Engine findings (subagent + coordinator, read-only)
- ROM node table at file `0x2CA908`: 48-byte records holding sub-table pointers
  (`0x082ca8ec`, `0x082ca98c`, `0x082ca9e4`, ...). Text leaves below them unresolved.
- Pop-up print routine around `0x080077xx` writes BG tilemap entries; `0x080077F4`
  loads struct byte `+0xd` as an index into a 12-byte-entry table at `r5 + 0x1a6c`,
  `+0x16` is the count. `0x4a10` expands byte strings via `0x6334` per child;
  `0x6334` is a renderer (walks 8-byte cells at `0x02005f99 + (desc[+0x7c] << 3)`,
  masks cell bytes 0 and 2, builds DMA descriptors - it does not itself write the
  tilemap).
- vramwatch (`tools/vramwatch.py`, committed this pass) reports the executing pc;
  the `+6212..+6251` writes at `0x0800747C` are a word-copy of the built buffer at
  `0x02006844` to VRAM `0x1E844+`. That buffer holds a transformed node record
  (pointer `0x080689BC`, `4b 00 6a 00` at +0x10), not raw string bytes. Cell table
  at `0x02005f99` and the buffer are byte-identical across frames 13465/13480/13850
  (pop-up on/off) - the pop-up text is assembled transiently, not staged in either.
- JP vs EN `vramfull` dumps at the pop-up frame (`work/gfx/p240/jp_vramfull.bin` vs
  `en_vram_13850b.bin`) differ in **zero** tilemap entries in `0x1D000-0x1FFFF`:
  the pop-up is untranslated on the EN build, as the vision read shows. Tilemap
  entries at `0x1D640` / `0x1E830` decode as general BG art, not font glyphs - the
  pop-up's tilemap row is not yet pinned.

### Next steps (in order, fresh session)
1. Pin the pop-up's tilemap row: single-step the print routine with `vramwatch.py`
   (`--off 0x1D000 --len 0x3000`, `--keys left`, step-from just before the L press
   on `beg_hint.txt`) and read the glyph tile indices it writes; map tile -> font
   glyph via the decoded table to recover the exact `ヒント数 選択` code sequence.
2. Search the ROM for that code sequence (custom encoding, not Shift-JIS; expect a
   byte array under the node tree at `0x2CA908`).
3. Patch: replace Japanese codes with ASCII (glyph = ASCII-33) in the located
   table, build with `build.py --scratch work/gfx/p240/scratch.gba`, and
   cold-route vision-prove **every** beginner-page option pop-up (HINT and each
   other option - the table likely holds all of them), not just HINT.
4. Land as a `patches/gfx_*.tsv` stage + gate test + text-index rows; coordinator
   builds before commit ("commit point" ping).

### Tree state
Docs-only + `tools/vramwatch.py` added. No stage, no cave, no scratch build, no
`build/` write. All RE work read-only on the JP ROM / existing `work/gfx/p240/`
dumps (EWRAM `en_wram_{13465,13470,13480,13850}.bin`, VRAM `en_vram_13460.bin`,
`en_vram_13850b.bin`, `jp_vramfull.bin`, `watch13600.log`, `rowtrace6040.log`).
