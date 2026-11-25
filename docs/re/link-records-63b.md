# Link-dialog records, painted half B (pass 63b, 2026-11-25, agent `LinkSaved`)

Five records lettered end-to-end (poke → measure → paint → emit → on-screen proof):
`gfx.linkmsg.setup` (0x3CA3C4, n=8), `gfx.linkmsg.startable` (0x3CB094, n=9),
`gfx.linkmsg.saved1` (0x3CB864, n=10), `gfx.linkmsg.saved2` (0x3CCB74, n=11),
`gfx.linkmsg.saved3` (0x3CD8C4, n=12). Everything lives in `work/gfx/p63b/`; the
coordinator reproduces the paint and owns `GFX_STAGES`, tests, battery, BPS, index rows.

## Final copy as painted (top,x = screen px; caps 5x7, 6 px advance)

| record | lines as painted |
|---|---|
| setup | `SETTING UP THE` (56,78) / `GAME. PLEASE WAIT.` (70,68) |
| startable | `GAME READY TO START.` (68,60) |
| saved1 | `SAVED GAME DATA EXISTS.` (49,51) / `CHOOSING START OVER` (64,67) / `ERASES THE SAVED DATA.` (80,55) |
| saved2 | `SAVED GAME DATA` (49,76) / `EXISTS BUT THE OPPONENT` (64,54) / `IS DIFFERENT` (80,86) |
| saved3 | `IF YOU DELETE THE SAVED` (49,53) / `GAME, IT WILL COUNT AS A` (64,56) / `DRAW. ARE YOU SURE?` (80,64) |

## v0.3 wording matched (grepped `text/*.tsv`, SJIS phrases 中断データ / 引き分け / 初めから)

* `text/script.tsv:0x2cceae` 中断データがあるけど、続きから始める？ -> "Continue from saved game?" —
  so 中断データ = "saved game", used everywhere here.
* `text/script.tsv:0x2cced7` 中断データは消えて、前回の対局は負けになってしまうけどいいかしら？ ->
  "If you delete the saved game, it will count as a loss. Are you sure?" — saved3 (same sentence with
  引き分け instead of 負け) takes exactly that pattern: "IF YOU DELETE THE SAVED GAME, IT WILL COUNT AS
  A DRAW. ARE YOU SURE?", and even keeps v0.3's line wrap (saved / game / ...). No contradiction with
  shipped text.
* `初めから` (the menu choice named inside saved1) is not in either text TSV (only 初/はじめ verbs), so
  there is no shipped wording to contradict; "START OVER" stands per the index proposal.
* 対局準備中 / しばらくお待ちください / 対局を開始できます appear nowhere in `text/*.tsv`; the
  `docs/re/link-records.md` proposals stand (startable wording forced by geometry, see below).

## Measured JP ink + live cell boxes (blue mask: B-R > 40; see gotchas)

JP ink extents (screen px) and the per-record cell coverage from the sentinel sweep. A painted EN
line may only put pixels inside a cell band that exists at every row it occupies.

| record | JP ink rows/x | live box (cells) | per-cell-row x coverage (px range) |
|---|---|---|---|
| setup n8 | L1 56-69 x73-165 c119.0; L2 70-88 x49-194 c121.5 | (40,48)-(200,96) | 48: 72-167, 56: 64-167, 64/72/80: 40-199, 88: 48-191 |
| startable n9 | 64-78 x60-178 c119.0 | (56,56)-(184,88) | 56/64/72: 56-183, 80: 56-175 |
| saved1 n10 | L1 49-63 x54-185 c119.5; L2 64-79 x46-200 c123.0; L3 80-96 x41-200 c120.5 | (32,40)-(208,104) | 40: 56-183, 48/56/64: 48-191, 72/80/88: 32-207, 96: 40-199 |
| saved2 n11 | L1 55-69 x47-194 c120.5; L2 70-86 x51-193 c122.0 | (40,48)-(200,96) | 48: 48-199, 56/64: 40-199, 72: 48-191, 80: 56-175, 88: 64-167 |
| saved3 n12 | L1 49-63 x50-193 c121.5; L2 64-79 x49-206 c127.5; L3 80-94 x36-205 c120.5 | (32,40)-(208,104) | 40: 48-191, 48/56: 48-199, 64: 40-199, 72/80/88: 32-207, 96: 32-191 |

This confirms the block-centring claim in `docs/re/link-records.md`: block bands
`y=7..57` (3 lines), `y=14..49` (2), `y=22..42` (1) inside the 64-px map area (screen y 40..103)
match the measured JP rows (49-96 / 55-88 / 64-79). The 1-line box is `(56,56)-(184,88)` and the
2-line boxes are `(40,48)-(200,96)` — narrower than the 3-line box at top and bottom rows.

## Geometry problems (why the copy is wrapped the way it is — no words were cut)

* **setup**: `SETTING UP THE GAME.` (120 px) does not fit anywhere: the rows its caps would occupy
  share the cell row y=56, whose band is only x64-167 (104 px). Wrapped at the word boundary ->
  "SETTING UP THE" (84 px in 64-167) + "GAME. PLEASE WAIT." (107 px).
* **startable**: `YOU CAN START THE GAME.` (137 px) > the whole 1-line band x56-183 (128 px). Kept
  the meaning in 119 px: "GAME READY TO START." (this is the one place the drawn copy deviates from
  the index proposal - geometry, not wording).
* **saved2**: `THE OPPONENT IS DIFFERENT` (149 px) is 5 px wider than any row-2 band (row 72 is
  48-191 = 144 px); the 2-line wrap 26/25 chars cannot fit. Re-wrapped into 3 lines
  (15/23/12 chars) on the 49/64/80 tops — every word kept.
* **saved1/saved3**: fit the 3-line band with room; saved3 additionally needed the comma and `?`
  glyphs, which Main added to `tools/gfx_font.py` in `78d78ae2be` (verified rendered at 4x in
  `pair_n12.png`).

## Findings worth keeping

* **Credited cells == HG-01 placements, exactly, for all five records** (decoded each record's 24x8
  `HG\x01\x00` map with `tools/hgmap.py` helpers and diffed against the tilecells sweep: no
  map-only or sweep-only cell). The committed `*_cells.txt` maps are therefore provably complete.
* **Tile 0 of every record is the solid plate tile**: HG-01 fills the 89 text-free cells of the 24x8
  area with tile 0, and filling its 0x20-byte window moves 25k-31k px. It is the first line of each
  map file (house format keeps it, same as `patches/gfx_linkfail_cells.txt`), and the painters left
  its bytes untouched.
* **Plate gloss poisons bright-only JP ink measurement**: the plate has a white sheen band at
  screen rows 48-56 (grey, R~G~B) that any luminance-only mask counts as kana and drags the line-1
  x-range ~17 px left. Use a blue mask (`B-R > 40`) for JP ink extents (EN ink cores are
  [222,239,247], `B-R=25`, so an EN ink mask needs `B>200 and B-R>15`).
* **Trap 1 (own roles base per record) confirmed again**: each record was painted with
  `--base work/gfx/p63b/jp_nN_gba_f007970.png` (its own poked JP shot).
* **Trap 2 confirmed**: unpoked, these payloads measure 0 px; every record was forced through the
  entry-pointer operand at `0x2CF59C` (little-endian of `0x082CF250+16n`), pattern in
  `work/gfx/p63b/poke_nN.tsv`.
* `tools/qa_shots.py`-style on-screen forcing worked unchanged from pass 61: entry n draws over the
  STARTING LINK PLAY slot at f7970 of `tools/routes/multiplayer.txt`.

## Reproduction (from repo root; all scratch, never `build.py`)

Pipeline point (once):

```
python3 tools/bps.py apply "rom/Hikaru no Go (Japan).gba" patches/hikago_v0.3_text.bps work/gfx/p63b/text.gba
python3 tools/text2.py insert work/gfx/p63b/text.gba text/untranslated.tsv work/gfx/p63b/text.gba
python3 tools/text2.py insert work/gfx/p63b/text.gba text/script.tsv work/gfx/p63b/text.gba
```

Per record N (payload span: n8 0x3CA3D4-0x3CB094, n9 0x3CB0A4-0x3CB864, n10 0x3CB874-0x3CCB74,
n11 0x3CCB84-0x3CD8C4, n12 0x3CD8D4-0x3CEC54; poke rows replace the 4 bytes at 0x2CF59C with LE of
0x082CF250+16N — files `poke_n8..n12.tsv`):

```
python3 tools/gfxpatch.py patch work/gfx/p63b/text.gba work/gfx/p63b/poke_nN.tsv work/gfx/p63b/jp_nN.gba   # JP control + roles base
LD_PRELOAD=$PWD/tools/mgba-build/mgba-shim.so python3 -X utf8 tools/mgba_run.py work/gfx/p63b/jp_nN.gba \
    --frames 7970 --route tools/routes/multiplayer.txt --shot 7970 --shot-out work/gfx/p63b
python3 tools/tilecells.py work/gfx/p63b/jp_nN.gba --route tools/routes/multiplayer.txt --shot 7970 \
    --from <payload-start> --to <payload-end> > work/gfx/p63b/cells_<name>_raw.tsv    # committed = gfx_link<name>_cells.txt
```

Paint (exactly as run; disjoint payloads, each based on `text.gba`):

```
python3 -X utf8 tools/gfx_atlas_text.py work/gfx/p63b/text.gba --run 0x3CA3D4 --map work/gfx/p63b/gfx_linksetup_cells.txt --base work/gfx/p63b/jp_n8_gba_f007970.png --line 56,78:"SETTING UP THE" --line 70,68:"GAME. PLEASE WAIT." --out work/gfx/p63b/p_setup.gba
python3 -X utf8 tools/gfx_atlas_text.py work/gfx/p63b/text.gba --run 0x3CB0A4 --map work/gfx/p63b/gfx_linkstartable_cells.txt --base work/gfx/p63b/jp_n9_gba_f007970.png --line 68,60:"GAME READY TO START." --out work/gfx/p63b/p_startable.gba
python3 -X utf8 tools/gfx_atlas_text.py work/gfx/p63b/text.gba --run 0x3CB874 --map work/gfx/p63b/gfx_linksaved1_cells.txt --base work/gfx/p63b/jp_n10_gba_f007970.png --line 49,51:"SAVED GAME DATA EXISTS." --line 64,67:"CHOOSING START OVER" --line 80,55:"ERASES THE SAVED DATA." --out work/gfx/p63b/p_saved1.gba
python3 -X utf8 tools/gfx_atlas_text.py work/gfx/p63b/text.gba --run 0x3CCB84 --map work/gfx/p63b/gfx_linksaved2_cells.txt --base work/gfx/p63b/jp_n11_gba_f007970.png --line 49,76:"SAVED GAME DATA" --line 64,54:"EXISTS BUT THE OPPONENT" --line 80,86:"IS DIFFERENT" --out work/gfx/p63b/p_saved2.gba
python3 -X utf8 tools/gfx_atlas_text.py work/gfx/p63b/text.gba --run 0x3CD8D4 --map work/gfx/p63b/gfx_linksaved3_cells.txt --base work/gfx/p63b/jp_n12_gba_f007970.png --line 49,53:"IF YOU DELETE THE SAVED" --line 64,56:"GAME, IT WILL COUNT AS A" --line 80,64:"DRAW. ARE YOU SURE?" --out work/gfx/p63b/p_saved3.gba
```

Emit + verify stages (round-trip applied == painted ROM, all five):

```
python3 -X utf8 tools/gfx_diff2tsv.py work/gfx/p63b/p_<name>.gba work/gfx/p63b/gfx_linkmsg_<name>.tsv --base work/gfx/p63b/text.gba
python3 -X utf8 tools/gfxpatch.py patch work/gfx/p63b/text.gba work/gfx/p63b/gfx_linkmsg_<name>.tsv <rt>.gba && cmp <rt>.gba work/gfx/p63b/p_<name>.gba
```

EN proof (per record): `python3 tools/gfxpatch.py patch work/gfx/p63b/p_<name>.gba work/gfx/p63b/poke_nN.tsv work/gfx/p63b/en_nN.gba` then the same
`mgba_run.py` shot line on `en_nN.gba`; crops via `sheet.py ... --crop 24,32,200,80 --zoom 4 --cols 1`
(20,32,208,80 for the 3-line ones).

## Artifacts (`work/gfx/p63b/`)

* stages: `gfx_linkmsg_setup.tsv` (103 rows / 2169 B), `gfx_linkmsg_startable.tsv` (77 / 1213),
  `gfx_linkmsg_saved1.tsv` (146 / 3601), `gfx_linkmsg_saved2.tsv` (169 / 2422),
  `gfx_linkmsg_saved3.tsv` (122 / 3874) — all base `text.gba`, payloads disjoint, tile 0 untouched.
* maps (committed-ready house format): `gfx_linksetup_cells.txt`, `gfx_linkstartable_cells.txt`,
  `gfx_linksaved1_cells.txt`, `gfx_linksaved2_cells.txt`, `gfx_linksaved3_cells.txt`.
* shots: `jp_n{8..12}_gba_f007970.png` (JP control + per-record roles base),
  `en_n{8..12}_gba_f007970.png`, 4x JP|EN crops `pair_n{8..12}.png` — each reads the intended
  English with no kana remnants in that record's own plate colours (verified by reading all five
  crops plus pixel ASCII of `en_n11` line 1, whose "D" looks thin in the webp preview but is complete
  on the ROM: rows 49-55 x130-134).
* pokes: `poke_n{8..12}.tsv`; scratch: `jp_nN.gba`, `p_*.gba`, `en_nN.gba`, `rt_*.gba`,
  `cells_*_raw.tsv`, `vf_n8.bin` (VRAM dump used to chase the plate-gloss trap),
  `analyze_ink.py` (JP ink extent probe — reusable for the next strip; belongs in `tools/` if the
  coordinator wants it committed).
