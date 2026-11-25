# Link-dialog record 3, the friend prompt (pass 64, 2026-11-25)

The last record of the `0x2CF250` table without English: entry 3 (`0x2CF280`, map `0x33E01C`,
record `0x3C5A34`, palette `0x325280`), which pass 62 had registered `dead` by judgement.
It is now `painted`: `patches/gfx_linkfriend.tsv` (103 rows, 2179 B) over payload
`0x3C5A44-0x3C66C4`, map `patches/gfx_linkfriend_cells.txt`, stage last in `GFX_STAGES`,
covered by `tests/test_gfx_linkmsg.py` (the stage-reproduction test now re-paints 12 records).

## Copy

JP `友達登録されていません` / `登録しますか？` -> `NOT REGISTERED AS A` (top 56, x 63) /
`FRIEND. REGISTER?` (top 70, x 68). The pass-62 proposal (`NOT REGISTERED AS A FRIEND.↓REGISTER?`)
as one line is 27 chars = 161 px, 1 px wider than this record's widest credited band (x40-199),
so the sentence breaks after `A`; nothing is abbreviated or reworded. v0.3 has no shipped
wording for 友達登録 (only `text/untranslated.tsv:81` 友達データを上書きしてもよろしいですか？ ->
"Overwrite the friends data?"), so the catalogue proposal's terms stand.

## Measurements (all at f7970 of `tools/routes/multiplayer.txt`, entry operand at `0x2CF59C`
repointed `50f22c08` -> `80f22c08` = table entry 3; poke `work/gfx/p64/poke_n3.tsv`)

* Live box from the `tools/tilecells.py` sweep (100 windows, `--from 0x3C5A44 --to 0x3C66C4`):
  credited glyph cells at cell rows 48-88, x 40-199 -> box `(40,48)-(200,96)`, identical to the
  other 2-line records (`setup`, `saved2`). This closes the "2-line box unmeasured" gap in
  `docs/re/link-records.md`: ink block `y=14..49` of the 64-px map area = screen rows 54-89.
* JP ink (`tools/gfx_inklines.py`, blue mask): line 1 rows 56-68 x47-192 (w 146, centre 119.5),
  line 2 rows 70-86 x73-163 (w 91, centre 118). English ink (`--en`): rows 57-63 x64-176
  (w 113, centre 120.0), rows 71-77 x68-168 (w 101, centre 118.0) - centred on the kana.
* JP-vs-EN shot diff: 4240 px, bbox x45-194 y54-89, entirely inside the box.
* Credited cells == HG-01 placements exactly for this record too (98 glyph tiles placed at
  exactly the measured cells, tile 0 = plate on all 90 band cells): pass 63b's finding holds for
  the sixth record, so the committed map is provably complete.

## Reproduction (scratch only; the coordinator's build owns `build/`)

```
python3 tools/bps.py apply "rom/Hikaru no Go (Japan).gba" patches/hikago_v0.3_text.bps work/gfx/p64/text.gba
python3 tools/text2.py insert work/gfx/p64/text.gba text/untranslated.tsv work/gfx/p64/text.gba
python3 tools/text2.py insert work/gfx/p64/text.gba text/script.tsv work/gfx/p64/text.gba
python3 tools/gfxpatch.py patch work/gfx/p64/text.gba work/gfx/p64/poke_n3.tsv work/gfx/p64/jp_n3.gba
LD_PRELOAD=$PWD/tools/mgba-build/mgba-shim.so python3 -X utf8 tools/mgba_run.py work/gfx/p64/jp_n3.gba \
    --frames 7970 --route tools/routes/multiplayer.txt --shot 7970 --shot-out work/gfx/p64
python3 tools/tilecells.py work/gfx/p64/jp_n3.gba --route tools/routes/multiplayer.txt --shot 7970 \
    --from 0x3C5A44 --to 0x3C66C4 > patches/gfx_linkfriend_cells.txt          # 247 s, 100 windows
python3 -X utf8 tools/gfx_atlas_text.py work/gfx/p64/text.gba --run 0x3C5A44 \
    --map patches/gfx_linkfriend_cells.txt --base docs/re/graphics/link_friend_forced.png \
    --line 56,63:"NOT REGISTERED AS A" --line 70,68:"FRIEND. REGISTER?" --out work/gfx/p64/p_friend.gba
python3 -X utf8 tools/gfx_diff2tsv.py work/gfx/p64/p_friend.gba work/gfx/p64/gfx_linkfriend.tsv --base work/gfx/p64/text.gba
python3 -X utf8 tools/gfxpatch.py patch work/gfx/p64/text.gba work/gfx/p64/gfx_linkfriend.tsv work/gfx/p64/rt.gba \
  && cmp work/gfx/p64/rt.gba work/gfx/p64/p_friend.gba                        # round trip
```

The payload is untouched by every other stage (`build` bytes at `0x3C5A34-0x3C66D4` equal the
post-text image's), so the stage is generated from `text.gba` exactly as the pass-61/63 stages
are; the drift assert confirms it in `build.py`.

## On-screen proof

Shot of the **shipped** build with only the entry operand poked
(`work/gfx/p64/built_poked.gba`, f7970): reads `NOT REGISTERED AS A / FRIEND. REGISTER?` in the
plate's own white-ink/dark-blue-outline roles (`--base docs/re/graphics/link_friend_forced.png`,
the record's own JP frame - pass 61's roles trap). JP|EN crop
`docs/re/graphics/link_friend_pair.png`. `tools/gfx_inklines.py --en` reports exactly the two
painted lines in the box band, no kana remnants.

## Why `dead` was replaced rather than proven

`友達登録` is not in any text table or route, and a real cable session would need two linked mGBA
instances: GBA link lives in mGBA's Qt frontend (`MultiplayerClient`), not in the headless
`libmgba` this harness drives, so the harness cannot run one. What we can say: the friends-data
confirm string (`text/untranslated.tsv:81`) proves the game has a friends registration feature, so
the record is plausibly reached at the end of a link match - and an unrepainted Japanese dialog in
a link session is worse than a painted record nobody sees. Painted, drift-asserted, and proven
renderable; that is the safe state for all 13 records.
