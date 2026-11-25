## Pass 45 (2026-11-24): komi/handicap value canvases lettered

- Painted - 17 new rows in `tools/gfx_matchlabels.py` -> `patches/gfx_matchlabels.tsv` (43 -> 59 label
  rows): the kanji komi digits 三/四/六/七 (`0x4E9FF4` / `0x4EA274` / `0x4E9DF4` / `0x4E9AF4`, each
  `+0x200`) as `3.5` `4.5` `6.5` `7.5`; 逆 `0x4E9A74+0x80` as a minus, so the komi ring reads `-3.5` /
  `-6.5` / `-7.5`; the no-komi pair 無 `0x4EA694+0x200` + コミ `0x4EA894+0x100` as `NONE` + `KOMI`; the
  eight handicap digits at `0x4E8204 + n*0x200` as `2`..`9`; the tail 置+子 `0x4E8104+0x100` as ONE
  `STONES` run, so the ring reads `9 STONES`; the pads' no-stone tile `0x7F1820+0x80` as `NONE` with the
  cyan disc cleared. 一 `0x4E8004` is left Japanese - no pad offers a 1-stone handicap, never DMA'd.
- Wording: `docs/decisions.md` rulings 12-18 (fit numbers there); `glossary.md` - 五目半 and 無 rows
  extended, 逆 and 子 (handicap tail) added.
- Method: spans are the *whole* contiguous run from `objmap.py --runs --rom-pool 0:0` (the pass-42
  sizing trap), every canvas read back off the scratch `work/gfx/p45/scratch.gba` with
  `tools/gfx_blocksheet.py` + the JP palette of a frame that paints it, then checked on screen with
  `tools/mgba_run.py --shot` over `match_komimap.txt` / `match_hcapmap.txt`; JP vs EN pairs
  `work/gfx/p45/{en,jp}/`, `hcap_val_cmp*.png`, `komi_pad_cmp*.png`, `plate_cmp.png`. No kanji ink is
  left under any painted cell, and `objmap.py --runs` on the scratch resolves each ring cell to the
  painted run.
- Shared art: `tools/gfx_present.py` over the pass-43 dumps - the negative komi frames reuse the
  positive digit canvas (三 at km3_f21840 next to 逆 at 0x11000), so one paint serves `3.5` and `-3.5`;
  the no-komi pair is resident on the summary row of every handicap frame too, where `NONE` + `KOMI`
  still reads; the tail run is resident at every handicap frame; the no-stone tile sits in VRAM at every
  frame (0x14180) but is only drawn under the cursor. `tools/objfind.py --dupes`: 置's one byte-identical
  twin is `0x4E9534`, already inside the painted `HANDICAP` run, so no JP 置 survives anywhere; 子, the
  komi digits and the no-stone tile have no copies.
- Index: `gfx.match.{komi,komirev,hcapvalues,hcapwords,padstone.none}` -> `painted` with the stage
  column set, `hcapvalues` gains `0x4E8804+0x200` (JP art there was already a baked Latin `5`, repainted
  in the same set as its neighbours), `hcapwords` ranges set to the live `0x4E8104+0x100`, and
  `gfx.match.deadtwins` trimmed `0x4E7E9C+0x1368` -> `0x4E7E9C+0x268` - the sweep's blanket range claimed
  the ring's live value family (ruling 18). `tools/textindex.py --check` clean, `docs/text-index.md`
  regenerated; `docs/re/graphics.md` §value canvases gains **Painted (pass 45)**.
- Test: `tests/test_gfx_matchlabels.py` count 43 -> 60 and its no-hyphen rule now only bans a hyphen at
  the end of a word, so a lone minus value sign passes; every row's `old` bytes byte-verify against the
  JP ROM; `python3 -X utf8 tools/check.py` green (81 passed, 1 skipped).
- Build-free by design: no `build.py`, nothing written under `build/`, no `qa_shots.py` - the painted
  image lives at `work/gfx/p45/scratch.gba`.

