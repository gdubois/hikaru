# Link dialog records 4-7 lettered (pass 63a, 2026-11-25, agent `LinkPair`)

Four records of the `0x2CF250` table lettered in English and proven on screen:
`gfx.linkmsg.1p` (entry 4, `0x3C66C4`), `gfx.linkmsg.2p` (entry 5, `0x3C7794`),
`gfx.linkmsg.ended` (entry 6, `0x3C88A4`, the first 1-line dialog measured live),
`gfx.linkmsg.error` (entry 7, `0x3C9074`, red palette). Painted as **one combined stage**
(payloads are disjoint): `work/gfx/p63a/gfx_linkmsg_p63a.tsv`, 405 rows / 12117 bytes,
every row inside a payload: 1p 105 rows/3426 B, 2p 111/3442, ended 70/1207, error 119/4042.
Nothing here is registered; the coordinator replays the recipe below.

## Wording (matched to shipped v0.3, not to the pass-62 proposal)

`text/untranslated.tsv` already ships this sentence in two records:
`0x684b0 通信エラーが -> Communication` and `0x684c0 発生しました -> error occurred`, i.e.
v0.3 says **"Communication error occurred"**, so the pass-62 proposal "A LINK ERROR
OCCURRED." for `0x3C9074` was *not* used. 通信設定 -> LINK/SETUP and 接続 -> CONNECT in
`glossary.md` give "CONNECTED AS 1P./2P." and "LINK ENDED."; `ケーブル` and `終了しました`
have no shipped wording anywhere (`text/script.tsv`, `text/untranslated.tsv`: no hits), so
"DO NOT UNPLUG THE CABLE / UNTIL THE LINK ENDS." and "LINK ENDED." stand as proposed.

Final lines (upper case, 5x7 caps, 6 px advance - `tools/gfx_atlas_text.py` does the font):

| record | line tops,x | text |
|---|---|---|
| 1p  | 48,70 / 64,50 / 80,58 | CONNECTED AS 1P. / DO NOT UNPLUG THE CABLE / UNTIL THE LINK ENDS. |
| 2p  | 48,70 / 64,50 / 80,58 | CONNECTED AS 2P. / DO NOT UNPLUG THE CABLE / UNTIL THE LINK ENDS. |
| ended | 68,87 | LINK ENDED. |
| error | 48,40 / 64,50 / 80,59 | COMMUNICATION ERROR OCCURRED / CHECK THAT THE CABLE IS / CONNECTED CORRECTLY. |

The 1p/2p line geometry is identical (only `1P`/`2P` differ) - measured JP ink extents
agree to the pixel for the two records, which is why that is safe.

## Recipe (all commands run from the repo root; reproduces byte-identically)

Stage point = text-inserted image, never `build/`:

```
python3 tools/bps.py apply "rom/Hikaru no Go (Japan).gba" patches/hikago_v0.3_text.bps work/gfx/p63a/text.gba
python3 tools/text2.py insert work/gfx/p63a/text.gba text/untranslated.tsv work/gfx/p63a/text.gba
python3 tools/text2.py insert work/gfx/p63a/text.gba text/script.tsv    work/gfx/p63a/text.gba
```

Force one entry by repointing the box-script record's entry operand at `0x2CF59C`
(`50f22c08` = entry 0 -> `0x082CF250+16n`); pokes live in `work/gfx/p63a/poke{4,5,6,7}.tsv`,
applied by `work/gfx/p63a/applypoke.py ROM POKE.TSV OUT` (asserts the old bytes match):

```
python3 work/gfx/p63a/applypoke.py work/gfx/p63a/text.gba work/gfx/p63a/poke4.tsv work/gfx/p63a/jp4.gba   # 5 for jp5, 6, 7 likewise
LD_PRELOAD=$PWD/tools/mgba-build/mgba-shim.so python3 -X utf8 tools/mgba_run.py work/gfx/p63a/jp4.gba \
    --frames 7970 --route tools/routes/multiplayer.txt --shot 7970 --shot-out work/gfx/p63a               # jp4/jp5/jp6/jp7 control shots
```

Cell map per record (one cold boot per 0x20 window; ~2.5 min for the 61-window 1-line
record, ~6 min for the 153-window error record):

```
LD_PRELOAD=$PWD/tools/mgba-build/mgba-shim.so python3 tools/tilecells.py work/gfx/p63a/jp4.gba \
    --route tools/routes/multiplayer.txt --shot 7970 --from 0x3C66D4 --to 0x3C7794 > work/gfx/p63a/gfx_linkmsg1p_cells.txt
# 2p: --from 0x3C77A4 --to 0x3C88A4 > gfx_linkmsg2p_cells.txt   (from jp5.gba)
# ended: --from 0x3C88B4 --to 0x3C9074 > gfx_linkmsgended_cells.txt (from jp6.gba)
# error: --from 0x3C9084 --to 0x3CA3C4 > gfx_linkmsgerror_cells.txt (from jp7.gba)
```

Blank control (entry poke + payload tile bytes zeroed) for measuring footprints, and the
blue-palette looker for the red record (see the palette trap below):

```
python3 work/gfx/p63a/applypoke.py work/gfx/p63a/text.gba work/gfx/p63a/blankonly4.tsv work/gfx/p63a/blank4.gba  # 5,6,7 likewise
python3 work/gfx/p63a/applypoke.py work/gfx/p63a/text.gba work/gfx/p63a/poke7blue.tsv work/gfx/p63a/jp7blue.gba
```

Paint chain (each record needs its own roles base - trap 1, quantified below), then emit:

```
W=work/gfx/p63a
python3 tools/gfx_atlas_text.py $W/text.gba --run 0x3C66D4 --map $W/gfx_linkmsg1p_cells.txt --base $W/jp4_gba_f007970.png \
  --line 48,70:"CONNECTED AS 1P." --line 64,50:"DO NOT UNPLUG THE CABLE" --line 80,58:"UNTIL THE LINK ENDS." --out $W/p1.gba
python3 tools/gfx_atlas_text.py $W/p1.gba --run 0x3C77A4 --map $W/gfx_linkmsg2p_cells.txt --base $W/jp5_gba_f007970.png \
  --line 48,70:"CONNECTED AS 2P." --line 64,50:"DO NOT UNPLUG THE CABLE" --line 80,58:"UNTIL THE LINK ENDS." --out $W/p2.gba
python3 tools/gfx_atlas_text.py $W/p2.gba --run 0x3C88B4 --map $W/gfx_linkmsgended_cells.txt --base $W/jp6_gba_f007970.png \
  --line 68,87:"LINK ENDED." --out $W/p3.gba
python3 tools/gfx_atlas_text.py $W/p3.gba --run 0x3C9084 --map $W/gfx_linkmsgerror_cells.txt --base $W/jp7blue_gba_f007970.png \
  --line 48,40:"COMMUNICATION ERROR OCCURRED" --line 64,50:"CHECK THAT THE CABLE IS" --line 80,59:"CONNECTED CORRECTLY." --out $W/p4.gba
python3 tools/gfx_diff2tsv.py $W/p4.gba $W/gfx_linkmsg_p63a.tsv --base $W/text.gba
```

Re-running that chain from `text.gba` gives a ROM byte-identical to the one these numbers
come from (`cmp` clean). On-screen shots (poked + painted):

```
python3 work/gfx/p63a/applypoke.py $W/p4.gba $W/poke4.tsv $W/en4.gba    # 5,6,7 likewise
LD_PRELOAD=$PWD/tools/mgba-build/mgba-shim.so python3 -X utf8 tools/mgba_run.py $W/en4.gba \
    --frames 7970 --route tools/routes/multiplayer.txt --shot 7970 --shot-out $W
```

## Measured boxes (live, f7970 of `tools/routes/multiplayer.txt`)

The script record places the 24x8 BG map at screen (24,40), so the map area is
(24,40)-(216,104). Cells are 8 px. "covered cells" = what the tilecells map credits;
"ink" = shot diff against the blank control (>30 per pixel).

| record | covered cells (screen px) | JP ink | EN ink |
|---|---|---|---|
| 1p | x 40..199, y 40..103 (20 cols x 8 rows) | 45,47-193,97 (6770 px) | 50,48-187,87 (1395 px) |
| 2p | x 40..199, y 40..103 (20 x 8) | 45,47-193,97 (6792 px) | 50,48-187,87 (1399 px) |
| ended (1 line) | x 56..183, y 56..87 (16 cols x 4 rows) | 59,62-182,82 (2360 px) | 87,68-150,75 (280 px) |
| error | x 32..207, y 40..103 (22 x 8) | 32,46-206,96 (7903 px) | 40,48-207,87 (1813 px) |

**What a 1-line dialog's live box actually is:** the 1-line box is *not* one cell row. Its
JP ink occupies map-area rows 22..42 (screen y 62..81) exactly as pass 62 guessed from the
static renders, but because kana are 16 px tall with a halo, the DMA'd slices occupy **four
cell rows** (screen y 56..87, map rows 2..5) and 16 columns (x 56..183, map columns 2..17).
Any EN line in a 1-line box must therefore be positioned inside y 62..81 and will still touch
3-4 cell rows; `tools/gfx_atlas_text.py` handles that (it paints whichever cell rows the line
covers). Re-measuring this record's map from a cold `tools/tilecells.py` run reproduced
`gfx_linkmsgended_cells.txt` byte-exactly (62 windows, `work/gfx/p63a/recells6.tsv`).
No 2-line record was in this slice, so `y=14..49` is still unconfirmed live.

The 3-line boxes differ between records: 1p/2p cover 20 columns (x 40..199) while the error
record covers the full 22 (x 32..207) - the JP lines are set at different column phases.

## Findings

* **Red palette needs a blue looker shot.** `tools/gfx_atlas_text.py roles()` identifies the
  outline nibble as the one whose base-shot colour has `B-R > 40`; in the red palette
  `0x3252B0` no halo nibble is blue (entry 1 = (248,48,48)), so painting `0x3C9074` from its
  own red frame resolves to `ink=outline=0` and paints nothing. Fix: shoot the same forced
  frame with entry 7's palette pointer swapped to the blue palette
  (`poke7blue.tsv`: `0x2CF2C8 b0523208 -> 80523208`) and use that PNG as `--base`; the
  painted nibbles are still 15/1, which the shipped red palette renders white +
  (255,49,49). Verified on screen: EN ink (255,255,255), halo (255,49,49), 100 % of halo px
  red-dominant, 0 blue - the EN comes out red.
* **Trap 1, quantified.** Reusing another dialog's shot for the error record is not merely
  "different bytes": with `docs/re/graphics/link_box_shipped.png` as `--base`, 36 of the 153
  tiles resolve to `(ink,outline)=(0,0)` (their glyph pixels are simply deleted) and 139
  resolve differently than with the record's own looker shot, into 84 distinct pairs such as
  `(1,3)`, `(10,15)`, `(7,3)`. With the record's own shot 109 tiles give the clean `(15,1)`,
  30 give faint-ramp pairs that still render, and 14 give `(0,0)` harmlessly (their JP tile is
  an empty or parked slice). Keep one base shot per record.
* **Faint halo nibbles are unusable ink, and one line is one character too long.** The
  leftmost cell of the error record's line 1 is (32,48), whose JP tile contains *only*
  nibble 11 - the palest halo ramp, (200,176,176) in the red palette, (184,184,200) in the
  blue one: it fails both role tests, so that tile has no ink nibble at all and any glyph
  pixel painted into it disappears (measured: the `C` of COMMUNICATION lost its left
  stroke). The record's letterable span (cells with a resolvable ink nibble) is therefore
  **x 40..207 = 168 px = 28 characters at 6 px**, while the shipped sentence
  `COMMUNICATION ERROR OCCURRED.` is 29 characters = 174 px and only fits centred at x=32,
  i.e. exactly into the dead cell. The sentence is kept word-for-word; the trailing period
  is dropped and line 1 is set at x=40 (`COMMUNICATION ERROR OCCURRED`, ink 40..207), which
  puts its centre at 123.5 against 118.5/117.5 for lines 2-3 and 119.5 for the JP block - a
  4 px right-shift of that one line, the only geometry concession in this pass. (x=32 with
  the period renders a `C` with a missing left edge; shorter wordings that fit at x=40 -
  e.g. the pass-62 proposal - contradict shipped text, so they were not used.)
* **One map cannot drive both 1p and 2p, but the geometry is shared.** Index-aligned over
  the payloads, 109 of 134 tile slots are byte-identical (pass 62's "127 byte-identical
  tiles" is a set-intersection over tile *contents*, not index-aligned); **every** pair of
  byte-identical tiles has the *same* cell set, and the 2p map has exactly one extra window
  (tile 134 at cell (136,80)). So the two maps are the same file with the offsets shifted by
  the payload delta 0x10D0, plus that one extra line - but `load_map` takes absolute ROM
  offsets, so the stage needs two map files. All other line parameters are shared.
* **No kana remnants, checked per tile, not by eye.** For every mapped tile the painted
  content was compared against the line canvas: all four records have 0 dropped glyph
  pixels and 0 clipped ones (133/134/61/153 tiles). Painted tiles are fully rewritten, so
  the only possible remnants would be JP ink in cells the map does not credit; the crops
  show none.
* Records still only appear by forcing the operand at `0x2CF59C` - the in-game triggers
  (cable pull, teardown, host/guest connect) remain unreached by any route.

## Artifacts (`work/gfx/p63a/`, for the coordinator to wire into `GFX_STAGES` + a test)

* Maps (house format, one line per 0x20 window): `gfx_linkmsg1p_cells.txt` (134 lines),
  `gfx_linkmsg2p_cells.txt` (136), `gfx_linkmsgended_cells.txt` (62),
  `gfx_linkmsgerror_cells.txt` (154). Raw measurement copies: `cells{4,5,6,7}_raw.tsv`.
* Stage: `gfx_linkmsg_p63a.tsv` (405 rows / 12117 B, all inside the four payloads).
* Shots: forced JP controls `jp{4,5,6,7}_gba_f007970.png`; blank controls
  `blank{4,5,6,7}_gba_f007970.png`; roles base for the red record
  `jp7blue_gba_f007970.png` (must be committed, like pass 61's `link_label_forced.png`, or
  the replay test cannot run); EN shots `en{4,5,6,7}_gba_f007970.png`.
* 4x JP|EN crops (`sheet.py`, crop `20,30,216,102`): `sheet4.png`, `sheet5.png`,
  `sheet6.png`, `sheet7.png` - left tile = forced JP frame, right tile = EN. They read, in
  order: "CONNECTED AS 1P. / DO NOT UNPLUG THE CABLE / UNTIL THE LINK ENDS." (blue), the
  same with "AS 2P." (blue), "LINK ENDED." (blue), and "COMMUNICATION ERROR OCCURRED /
  CHECK THAT THE CABLE IS / CONNECTED CORRECTLY." (red).
  ```
  python3 .agents/skills/translate-retro-game/scripts/sheet.py --crop 20,30,216,102 --zoom 4 \
      work/gfx/p63a/jp7_gba_f007970.png work/gfx/p63a/en7_gba_f007970.png --out work/gfx/p63a/sheet7.png
  ```
* Scratch helpers kept: `applypoke.py` (byte pokes with old-byte assert), `lines.py`.

Not done here / not checked: the 2-line records (`0x3C5A34`, `0x3CA3C4`, `0x3CCB74`) and the
remaining 3-line ones (`0x3CB864`, `0x3CD8C4`) are untouched; nothing was built, registered
or committed, and the battery/smoke/BPS are the coordinator's.
