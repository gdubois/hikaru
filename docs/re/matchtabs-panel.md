# match_tabs blue panel: 初心者設定変更 vs EN "FIRST" (MatchTabsPanel, 2026-12-11)

Scope: the in-match SELECT-bar blue word panel, 初 tab, `tools/routes/match_tabs.txt`
f21900 (battery `match_tabs`, DIFF 4013 px). Read-only RE; the fix landed with this entry.

## Verdict

**(a) EN wording is wrong.** "FIRST" translates the *tab name* 初手; the panel's JP word
is 初心者設定変更, ruled `BEGINNER SETTINGS` (decisions.md #10). The panel is NOT
runtime-composed (compose.md pass 16 settles it); the EN glyphs live in a reviewed stage:
`patches/gfx_barwords.tsv` row 5205708 (0x4F6ECC), `WORDS[5]` in `tools/gfx_barwords.py`.
The pass-131 status note ("runtime-composed - absent from every stage TSV") is wrong in
both halves: the JP string is absent from every text source because it is baked art, and
the EN word is present in gfx_barwords.tsv.

## Measured (both sides, `work/qa/shots/match_tabs_pair.png`)

- Word canvas: 112x16 px at screen (64,61)-(175,76) (compose.md §(a), gfx_barwords.py
  ORIGIN); the purple-bordered blue panel is engine furniture around it.
- JP: 初心者設定変更 - 7 glyphs x 16 px = exactly the 112 px canvas; ink spans it fully.
- EN: "FIRST" - 29 px centred (px0=41, py=4): ink screen (105,65)-(133,71).
- Causality proof: compose.md §(a) mutation - painting word 4 changed f20600 bbox
  (80,61)-(142,76), word 0 changed f18000 (80,61)-(134,76); strip k feeds tab k.
- Frame map: qa_tour.py SCREENS match_tabs = [15400,16700,18000,19300,20600,21900];
  21900 = 初 tab.

## JP glyph source (baked art, not text)

- ROM 0x4F6ECC..0x4F704B - 0x380-byte 4bpp chunky strip (low nibble = left), 28 tiles
  of 8x8; four OBJ cells stored right-to-left (+0x000 cell A x160 w16, +0x080 cell B
  x128 w32, +0x100 cell C x96 w32, +0x180 cell D x64 w32), copied verbatim to OBJ VRAM
  0x10500. Family: six blocks 0x4F5D4C + 0x380*k, k=0..5.
- Reach: action-menu node table 0x2CDB30 (20-byte nodes; word 2 = bar-word pointer,
  word 3 = bubble strip record; node 5's bubble = record 0x4FB05C, payload 0x4FB084,
  shipped as gfx.bubble.beginner).
- Not text anywhere: 0 SJIS hits (compose.md); 0 hits of 初心者設定変更 in text/,
  patches/ and docs/re/hikago/hikago.xml (v0.3 xml carries story dialogue only).

## EN glyph source (shipped gfx stage)

- `tools/gfx_barwords.py`: WORDS[5] was "FIRST", 5x7 caps centred on the canvas; row k
  written at WORD0 + 0x380*k; build.py applies the stage in place.
- `patches/gfx_barwords.tsv` row 5205708 (0x4F6ECC) - the row carrying FIRST.
- `tests/test_gfx_barwords.py` pins every row to block(WORDS[k]); the pipeline is
  consistent, the word choice was the defect.

## Root cause of "FIRST"

- `glossary.md:58` ("bar words") labelled the six strips by tab name
  "(パス 終局 投了 中断 待った 初手) | PASS / END / RESIGN / PAUSE / UNDO / FIRST";
  pass 17 chose words "from v0.3 prose + the tab glossary" (docs/passes/pass-17-...);
  compose.md §(a) repeated the same tab-name labelling (block 5 "初手").
- The actual block-5 JP content is 初心者設定変更 (graphics.md in-match table:
  初 tab -> 初心者設定変更 -> "Beginner settings"). Two errors stacked: the tab name
  was translated instead of the panel word, and glossary line 57 (初手 tab) bans
  "FIRST" as an alternative anyway.

## Adjacent flag, resolved by the same ruling

- glossary line 58 was loose on block 1 too: 終's panel word is 終局確認 (graphics.md),
  not 終局, and decisions #10 rules bar word 2 = "END GAME" while "END" shipped. Same
  root (tab-name labelling); both words repainted in the same regeneration.

## Fix (landed with this entry)

1. `tools/gfx_barwords.py`: WORDS[2] = "END GAME", WORDS[5] = "BEGINNER SETTINGS"
   (ruling 10 verbatim: PASS, END GAME, RESIGN, PAUSE, UNDO, BEGINNER SETTINGS).
   Fit at 5x7 caps gap 1: END GAME = 8*6-1 = 47 px, BEGINNER SETTINGS = 17*6-1 =
   101 px, both <= the 112 px canvas; the painter length-checks.
2. Regenerated `patches/gfx_barwords.tsv`: rows 1 and 5 change; rows 0, 2, 3, 4
   byte-identical (drift assert safe).
3. No test edit: test_gfx_barwords.py derives expectations from WORDS.
4. Doc rows corrected: glossary.md:58 (panel words + ruling 10), compose.md §(a)
   block labels (終局確認 / 初心者設定変更), text-index.tsv gfx.barwords row.
5. Coordinator rebuild + battery: match_tabs DIFF row moves at f21900; pair re-shot.

## Method note

No fresh emulator runs in the recon session (scout had no shell): the battery pair was
read directly and matched every documented state; the mutation proofs plus painter and
TSV row pin both sources. The fix pass re-shoots the pair on the built ROM.