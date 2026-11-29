# Kana-ink hunt (glyph bitmaps), game 1 — 2026-11-29

The text half of this job is closed (`docs/re/untranslated.md`: 0 pointer-referenced JP
runs). This is the *bitmap* half: does the built EN cart or any EN screen still draw a
Japanese glyph — hiragana, katakana or kanji — as art? Matching is by **shape**: the
shared detector (`tools/shared/tools/kana_ink.py`) compares the colour-blind class layout
of 8x8 windows, so it finds a glyph regardless of palette, and it deliberately ignores
encoding, pointers and liveness. Game 2's driver (`hikaru2/tools/kanahunt.py`) is the
structural model; every address below is this cart's (AKJE base `rom/Hikaru no Go
(Japan).gba`, build `build/Hikaru no Go (English).gba`).

## Commands

```
python3 -X utf8 tools/kanahunt.py                    # both modes, compressed hit list
python3 -X utf8 tools/kanahunt.py --only shot        # battery only
python3 -X utf8 tools/kanahunt.py --only rom         # ROM sweep only
python3 -X utf8 tools/kanahunt.py --rows             # every hit row, not compressed runs
python3 -X utf8 tools/raw_sheet.py OUT --lo LO --hi HI [--fmt raw8]   # JP block over EN block
python3 -X utf8 tools/raw_sheet.py OUT --sel work/gfx/g1hunt/survivors.gfx_bubbles.tsv.hex
python3 -X utf8 tools/shared/tools/survview.py ROM OUT.png work/gfx/g1hunt/survivors.NAME.tsv.hex ...
```

Full captured run: `work/gfx/g1hunt/hunt.txt` (compressed) and `hunt_rows.txt`
(`--rows`, every offset). Maps the driver writes: `mapA/mapK/mapS/mapC.tsv` in
`work/gfx/g1hunt/`. `tools/kanahunt.py:67-72` has a sibling-repo fallback for `kana_ink.py`
that fired only while this clone's `tools/shared` pointer lagged (174fb37 predated the
detector). Pass 79 bumped the pointer to `56eb937`, which ships `kana_ink.py` and
`survview.py`, so the fallback no longer runs; it stays as a guard for a stale checkout.

## Template sets

**A — the name-entry kana keyboard, SJIS-labelled (game 2's set A equivalent).**
The three keypad rows are BE-SJIS u16 at `0x06811C` (alnum) / `0x0681F0` (katakana) /
`0x0682C4` (hiragana), 90 cells, `code = row*15 + col` (docs/re/name-entry.md: the engine
reads `char = BE16(table[mode] + 2*code)` at `0x081AD4C`). Key faces are the 15x14 blocks
at `(16c+1, 46+16r)` with dark separators on `x = 16c`, `y = 12+16r`; glyph ink runs
`y = 47+16r..58+16r`, `x = 16c+2..16c+14` — read pixel-by-pixel off
`work/qa/shots/name_entry_jp.png`, and `work/gfx/g1hunt/grid_test.png` is the overlay that
proves the boxes land in the key gaps. Six 8x8 windows per key (rows 40/48/56 + 16r,
columns 16c and 16c+8) = 468 map rows, 348 usable keys (the flat top-band windows fall
under `--classes 4`). Only the hiragana panel is in the battery, so only that row is
mapped; katakana would need a shot from route `p68_a3.txt` (none shipped). A template is a
fragment of a ~12x12 glyph, so every match is exact by construction.

**B — the kana-carrying art records.**
Seven 8bpp verbatim HG-04 scene payloads pinned by docs/re/chrome.md: `0x592860` tatami
hanging scroll, `0x5B1350` club-room banner 「将棋部」 + blackboard, `0x5C5630` Hikaru's
room (control, no lettering), `0x5CD380`/`0x5D6750`/`0x5DFC60`/`0x5E90B0` town scenes.
Plus the three name-entry keyboard label records `0x3E3324` (hiragana) / `0x3E6274`
(katakana) / `0x3E9044` (A-Z), and the chunky-4bpp rank-bubble blocks `0x4FFB04`,
`0x4FFF04`, `0x500724` (docs/re/graphics.md:668 — `ランクが上がりました`). Whole payloads,
labelled with the carrier header, because an art payload is a per-carrier fragment pool
with no SJIS table: mapS 4047 rows, mapK 1474 rows.
Measured record geometry (2026-11-29): the keyboard records are HG-04, bpp 4, 128 entries,
8192 payload bytes — 64-byte entries = **16x8 px** label blocks. kana_ink's 32-byte tile
window therefore keys the *top 16x4 half* of a label block. A full 16x8 block comparison
is not expressible in its 8x8 tile model, so mapK keys are half-glyph shapes: they are
good at finding the same half elsewhere, weak as identity — one of them fires 214 times
across the cart. Read the mapK dup counts as a survey, not a defect list.

**C — survivor scan of our own patches.**
Every span the shipped stages paint (`patches/gfx_*.tsv` + `patches/nameentry_az.tsv`,
runs merged at gaps <= 0x200) is templated from the **JP** bytes of that same span, then
scanned in the **EN** build: a hit that is also byte-identical is art the patch never
touched. 4346 map rows, 3449 keys.

## Results

Shot mode = every `work/qa/shots/*_en.png` that exists (19) plus the JP panel shot as a
control. Control behaviour is right: set A's 348 keys all self-hit
`work/qa/shots/name_entry_jp.png`, and 17 of 19 EN screens score 0.

| shot set | EN screens with hits | hits |
|---|---|---|
| A (348 panel-kana keys) | `name_entry_en` 6, `name_warn_en` 6 | prompt row `y=40` at x 120/128/136/192/224, key grid at 208,104 |
| B, mapK (keyboard + rank shapes) | `archive` 3, `hub` 3, `modes` 3, `boot` 1, `title` 2 | codes `0x3E9044`, `0x500724`, `0x4FFF04` |
| B, mapS (scene payloads) | `hub` 281, `modes` 281, `archive` 280, `options` 223, `komi_values` 202, `hcap_values` 194, `match_setup` 191, `beginner_page` 185 | codes `0x5C5630`, `0x5E90B0` |
| C (JP bytes of repainted spans) | `boot` 1, `title` 1 | `gfx_matchlabels.tsv` at 192,72; `gfx_rankup.tsv` at 144,136 |

ROM mode, set B (whole-cart sweep, JP and EN scanned separately):

| map | residues | JP hits | EN hits | hits outside every template range | of those in art no stage repaints |
|---|---|---|---|---|---|
| mapS raw8 64 B | 0x00/10/20/30 | 1080 / 613 / 1160 / 1156 | 1081 / 613 / 1160 / 1156 | 12 / 24 / 20 / 17 (EN +1: `0x3cd040`) | all of them |
| mapK chunky4 32 B | 0x04 / 0x14 | 1243 / 1209 | 1163 / 1165 | 614 / 490 (EN 602 / 475) | 577 / 455 (EN 579 / 454) |

mapK's unpatched dups sit mostly under the label-atlas band `0x351874-0x3E6234`
(docs/re/graphics.md:412 — the same font as the keyboard records) and the scene band
`0x5c-0x7f`; per-container counts are printed by the driver. They also fire in ranges that
are not art at all (`0x08a864` etc.), which is the half-glyph key weakness above.

ROM mode, set C — tiles the shipped stages left byte-identical (449 total):

| stage | survivors / tiles | stage | survivors / tiles |
|---|---|---|---|
| `gfx_bubbles` | 244 / 789 | `gfx_rankup` | 28 / 96 |
| `gfx_matchlabels` | 37 / 920 | `gfx_begpage` | 12 / 320 |
| `gfx_panel` | 41 / 104 | `gfx_plate` | 10 / 26 |
| `gfx_rankdown` | 35 / 96 | `gfx_platedrop` | 6 / 35 |
| `gfx_labels` | 32 / 170 | `gfx_linkconn` 3, `gfx_linkmsg` 1 | |
| `gfx_barwords`, `gfx_tabs`, `gfx_marquee`, all seven `gfx_link*` except the two above, `nameentry_az` | 0 | | |

## Triage

| # | hit class | where | what is actually drawn | verdict |
|---|---|---|---|---|
| 1 | set A, 6 cells on `name_entry_en` / `name_warn_en` | screen prompt row `y=40` (x 120/128/136/192/224) and key cell 208,104 | the EN name-entry screen is fully English (`ENTER A NAME AND PRESS THE …`, A-Z, a-z, 0-9, symbols, OK — viewed). The hits are Latin glyphs whose 8x8 *fragment* equals a kana fragment: the kana keys and the Latin keys come from the same 16x16 label font, and a fragment of `ほ` can be identical to a fragment of a letter | **not a fix candidate** |
| 2 | set B mapK on `archive`/`hub`/`modes`/`boot`/`title` | cells at 192,32-48 / 120,56 / 104,104 / 144,136 | the A-Z keyboard label record (`0x3E9044`, the live name-entry grid) and rank-bubble chrome (`0x500724`, `0x4FFF04`) half-shapes colliding with Latin UI text and bubble edges | **not a fix candidate** |
| 3 | set B mapS on 8 EN screens (185-281 each) | the whole screen body | the JP **scene backgrounds** are drawn verbatim in the EN build: Hikaru's room (`0x5C5630`) on hub/modes/archive, town street (`0x5E90B0`) on the value/setup screens. Their **lettering** is what chrome.md pinned; the backgrounds (manga cover, monitor, furniture) carry no UI text. `work/qa/shots/hub_en.png` viewed: no legible JP text | **deliberate JP scenery** |
| 4 | set B mapS ROM dups, 12-24 per residue, all "unpatched" | `0x5aeb80..0x7c2800` etc. | other scene records reusing the same 8bpp tiles (class-layout equal). Byte-comparing the whole payloads: `docs/re/chrome.md:42` already measured `0x5C5640-0x5CD380` byte-identical JP/EN | **deliberate JP scene art, no new candidate** |
| 5 | set B mapK ROM dups, 454-579 in unpatched art | label-atlas band `0x35-0x3e`, scene band `0x5c-0x7f`, plus non-art ranges (`0x08a864`, `0x143744`) | top-16x4-halves of the kana label font recurring in other JP art, in compressed/code data, and in scene chrome. One key firing 214 times across the cart is a weak key, not 214 defects | **documented noise (key weakness), no candidate** |
| 6 | set C survivors, 449 tiles | `work/gfx/g1hunt/survivors.gfx_*.hex` | chrome, proven two ways: (a) JP-over-EN tile sheets — `rank.png` shows the rank art re-lettered (`ランクが上がりました` → `YOUR RANK WENT UP/DOWN`), `bubbles.png` shows the dialog bubbles re-lettered to English; (b) the survivor-only sheets `surv_bub.png` (244 tiles) and `surv_other.png` (205) are bubble fills, arrowheads, hatch/dither and label-block fragments, no kana | **not a fix candidate** |
| 7 | set C on `boot_en` 192,72 and `title_en` 144,136 | one 8x8 cell each | single chrome fragment of a repainted span (`gfx_matchlabels`, `gfx_rankup`) colliding with the boot/title screen pixels | **not a fix candidate** |

**Fix candidates: 0.** Nothing in the EN cart draws a Japanese glyph that the battery
covers.

**Re-run 2026-11-29 (after pass 78, same build, `--only rom`):** the survivor set is
identical - `gfx_matchlabels` 37, `gfx_panel` 41, `gfx_rankup` 24, `gfx_rankdown` 27,
`gfx_plate` 10, `gfx_platedrop` 6, `other` 205, every other stage 0. Item 6 re-read at the
tile level with the shared montage tool (`work/gfx/g1hunt/surv_all.png`,
`surv_zoom2.png`, `surv_other2.png`): the residue is bubble outline arcs, antialiased
curves, gradient fills, dither/hatch and single stray pixels - no tile in the set carries a
glyph body, in the patched stages or outside them. Tightening `--rom-classes` from 3 to 4
shrinks the counts only slightly (the chrome here is 4-class), which confirms the keys are
*fragment* keys, not whole-glyph ones: a match is a shape coincidence, never evidence of a
drawn kana. Fix candidates from the re-run: 0.

## What the hunt does *not* clear

- The **scene signage** chrome.md pinned is still JP in both carts and is genuinely
  Japanese ink: tatami scroll `0x595D30..0x5985B0`, club banner 「将棋部」
  `0x5B33A0..0x5B8420`, blackboard `0x5B3E20..0x5B5720`. It is not a new finding and it is
  not reachable for QA (no route to those scenes, chrome.md:130). Cross-check run here:
  none of those 71 pinned tiles is duplicated anywhere else in the cart (0 hits in
  `hunt_rows.txt`), so repainting a pinned tile cannot leak into another scene.
- The battery has no **in-match HUD / dialog-bubble** screen and no **rank-up banner**
  screen, so those two art families are cleared only at ROM level (items 2 and 6), not on
  screen. Routes `rankup*`, `win9_record`, `match_commits` exist if someone wants the
  shots.
- The **katakana** keyboard panel has no shot, so its 90 keys are unmapped (set A covers
  hiragana only). Its art record `0x3E6274` is in set B, and per docs/re/name-entry.md the
  EN panel defaults to the A-Z grid.
- Shape matching is colour-blind: two glyph-like fragments in different palettes match,
  which is why the weak mapK halves (item 5) and single-cell items 2/7 fire at all.
