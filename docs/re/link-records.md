# The link-dialog record table (pass 62, 2026-11-25, agent `LinkRecords`)

Static pass: read the whole table, render every record, transcribe it. Nothing here was
painted or registered. **Superseded by pass 63**: all 12 reachable records are lettered and shipped
(pass 61 and 63a/63b); the final copy for every row is in `docs/text-index.tsv`, the measurements in
`docs/re/link-records-63a.md` and `docs/re/link-records-63b.md`. The transcriptions below still stand.

## The table

`0x2CF250`, 16-byte entries, **13 of them** (`0x2CF250` … `0x2CF31F`). All pointers are
bus addresses (`-0x08000000` for file offsets):

```
u32 map ptr      HG-01 24x8 BG map   (payload 0x180, maps abut at stride 0x190)
u32 record ptr   HG-04 bpp=4 tile record (the pass-59 chain 0x3C2FC4 … 0x3CEC54)
u32 palette ptr  HG-03 16-colour table: 0x325280 for 11 records,
                 0x3252B0 (red, the error palette) for 0x3C4724 and 0x3C9074
u32 0            always zero in these 13 entries
```

* Extent: the entry before `0x2CF250` is a BG map's tail, so the table really starts
  there. The walk stops after 13 because the entry at `0x2CF320` has the same shape but
  other container types — `[0x44A374 HG-02 frame art][0x4F309C HG-05 label canvas]
  [0x3251A0 HG-03 palette]` — and the rows after it are variable-length. That is the
  OBJ-composed dialog family (the plate-label territory of pass 23/59), not a BG-record
  pair, and it is **not** walked here.
* The records abut: `record[n+1].hdr == record[n].hdr + 16 + blocks*64`, so the 13
  payloads are exactly the pass-59 chain from `0x3C2FC4` to `0x3CEC54`.
* Nothing in code carries a per-record pointer literal (each pointer occurs only inside
  the table); the table base itself is referenced once, at `0x2CF59C`, inside a
  higher-level dialog list around `0x2CF44C-0x2CF8B0`. So the engine picks a dialog by
  row index, and no record here is provably dead from pointers alone.

## The pairing / placement rule (pinned by `tests/test_hgmap.py`)

Map entry = `0xF000 | tile`, tile index `t` → the 32-byte chunky 4bpp tile at
`payload + 32*t` (`tools/atlas_codec.dec`, low nibble = left column, index 0 = palette 0).
Map cell `(col, row)` → screen `(24 + 8*col, 40 + 8*row)`. That reproduces, for the
shipped record `0x3C2FC4`, every one of the 147 measured live cells in
`patches/gfx_link_cells.txt` and nothing else — measured at f7970 by `tools/tilecells.py`.

The record payload is **not** a glyph set the engine kerns: it is the row-major 8x8
slice of the whole pre-rendered text block, and the map is what puts the slices back in
order. The block is 24 slices wide and the record stores it row-major (band `t // 24`,
slice `t % 24`); the map restores the order, and slices that land outside the box are
parked in map rows 6-7. Consequences for whoever paints:

* each record is one pre-rasterised sentence - an EN line has to be re-rendered as a
  whole the way `tools/gfx_link.py` does it, not substituted glyph by glyph;
* glyph tiles are per-message copies: the two records that share a sentence
  (`0x3C2FC4`, `0x3C4724`) have only 10 byte-identical tiles (147 vs 151 distinct),
  because the sentence is re-rasterised at a different column phase;
* the text block is centred in the 64-px map area: ink runs `y=7..57` for 3 lines
  (51 px), `y=14..49` for 2 lines, `y=22..42` for 1 line - so 1-line and 2-line dialogs
  use shorter boxes than the measured 3-line box `(32,40)-(208,104)`;
* kana are 16 px tall, ~24 px pitch, so a line holds at most 8 full-width glyphs.

## Rendering

```
python3 tools/hgmap.py "rom/Hikaru no Go (Japan).gba" --list
python3 tools/hgmap.py ROM --all --out work/gfx/p62            # full 24x8 box
python3 tools/hgmap.py ROM --all --crop --scale 6 --out work/gfx/p62/lines
```

Renders: `work/gfx/p62/record_<HDR>.png` (full box) and
`work/gfx/p62/lines/record_<HDR>.png` (cropped to the text block - these are what the
transcriptions were read from). `--lo/--hi` restrict by header offset.

## Transcriptions (all 13 read cleanly; `↓` = line break)

| record | map | pal | lines | JP as drawn | proposed EN | guess |
|---|---|---|---|---|---|---|
| 0x3C2FC4 | 0x33DB6C | 325280 | 3 | 通信を開始します↓ケーブルが正しく接続されて↓いるか確認してください | STARTING LINK PLAY.↓CHECK THAT THE CABLE IS↓CONNECTED CORRECTLY. | already painted (`gfx_link_dialog.tsv`) |
| 0x3C4254 | 0x33DCFC | 325280 | 1 | 接続中です | CONNECTING. | handshake in flight |
| 0x3C4724 | 0x33DE8C | 3252B0 | 3 | 通信に失敗しました↓ケーブルが正しく接続されて↓いるか確認してください | LINK FAILED.↓CHECK THAT THE CABLE IS↓CONNECTED CORRECTLY. | no partner answering |
| 0x3C5A34 | 0x33E01C | 325280 | 2 | 友達登録されていません↓登録しますか？ | NOT REGISTERED AS A FRIEND.↓REGISTER? | friend registration (likely dead) |
| 0x3C66C4 | 0x33E1AC | 325280 | 3 | 1Pとして接続しました↓通信終了までケーブルを↓抜かないでください | CONNECTED AS 1P.↓DO NOT UNPLUG THE CABLE↓UNTIL THE LINK ENDS. | host side, connected |
| 0x3C7794 | 0x33E33C | 325280 | 3 | 2Pとして接続しました↓通信終了までケーブルを↓抜かないでください | CONNECTED AS 2P.↓DO NOT UNPLUG THE CABLE↓UNTIL THE LINK ENDS. | guest side, connected |
| 0x3C88A4 | 0x33E4CC | 325280 | 1 | 通信を終了しました | LINK ENDED. | link teardown |
| 0x3C9074 | 0x33E65C | 3252B0 | 3 | 通信エラーが発生しました↓ケーブルが正しく接続されて↓いるか確認してください | A LINK ERROR OCCURRED.↓CHECK THAT THE CABLE IS↓CONNECTED CORRECTLY. | cable drop in a match |
| 0x3CA3C4 | 0x33E7EC | 325280 | 2 | 対局準備中です↓しばらくお待ちください | SETTING UP THE GAME.↓PLEASE WAIT. | waiting for the partner |
| 0x3CB094 | 0x33E97C | 325280 | 1 | 対局を開始できます | YOU CAN START THE GAME. | both sides ready |
| 0x3CB864 | 0x33EB0C | 325280 | 3 | 中断データがあります↓初めからを選択すると↓中断データは消去されます | SAVED GAME DATA EXISTS.↓CHOOSING START OVER ERASES↓THE SAVED DATA. | resuming a saved link game |
| 0x3CCB74 | 0x33EC9C | 325280 | 2 | 中断データがありますが↓相手が異なります | SAVED GAME DATA EXISTS↓BUT THE OPPONENT IS DIFFERENT | saved game, other partner |
| 0x3CD8C4 | 0x33EE2C | 325280 | 3 | 中断データを消去します↓前回の対局は引き分けと↓なりますがよろしいですか？ | IF YOU DELETE THE SAVED↓GAME, IT WILL COUNT AS A↓DRAW. ARE YOU SURE? | confirm delete |

No record is art-only and none is unreadable: every one composes to legible kana at the
16-px size, and the two error records come up in the red palette `0x3252B0`.

Cross-checks that the pairing and reading are right:

* `0x3C4724` composites to exactly the known `通信に失敗しました` + the same two
  continuation lines as the shipped dialog (the pass-60 sanity check).
* `0x3C66C4` and `0x3C7794` are the same composed plate: 127 of their tiles are
  byte-identical (133 vs 134 distinct nonzero tiles) and their line 2 agrees at 1.000,
  so only the leading 1P/2P glyph differs - exactly what the reading predicts.
* The shared sentence is re-rasterised per message: best-shift ink agreement between
  line 2 of `0x3C4724` and line 2 of `0x3C9074` is 0.994 while only 5 of their tiles are
  byte-identical (and `0x3C2FC4` line 2 vs `0x3C4724` line 2 is 0.999).

## What is still unknown (no guessing)

* **Reachability.** No route in `tools/routes/` reaches any of these but the shipped
  three-line box; the failure/error dialogs need a link with no partner or a pulled
  cable, and the `中断データ` three need a saved link game. Whether `0x3C5A34`
  (friend registration) is reachable at all is open: `友達` and `登録` appear nowhere
  else in `docs/text-index.tsv` or any routed screen - marked `dead` in `rows.tsv`.
* **On-screen boxes** for the 1-line and 2-line records. Only the 3-line box
  `(32,40)-(208,104)` is measured live; the shorter dialogs need the same
  `tools/tilecells.py` treatment on a screen that shows them (their ink boxes are
  `y=22..42` and `y=14..49` inside the 64-px map area).
* **The `初めから` menu label**, referenced inside `0x3CB864`'s copy, is not itself in
  this table; the proposed EN for that row assumes "START OVER".
* No emulator was run in this pass (static analysis only), so every screen guess above
  is from the copy itself plus the pass-59/60 measurements.
