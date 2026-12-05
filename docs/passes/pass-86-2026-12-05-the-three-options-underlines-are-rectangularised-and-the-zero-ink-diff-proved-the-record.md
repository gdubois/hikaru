## Pass 86 (2026-12-05): the three options underlines are rectangularised, and the zero-ink diff proved the record

User report: on the options screen the three underlines (RENAME / ERASE DATA / END) are
"jaggy and unclean" - JP brushstrokes with stray pixels and ragged ends. Pass 8 kept their
bytes identical, pass 72 re-typeset the words around them but left the strokes alone.

## What the bars are

`docs/re/graphics.md` "Options labels" already pinned the label art: ROM **0x3C2044-0x3C2F84**,
4bpp chunky tiles, underline = palette indices 8 (blue), 9 (dark), 10 (green). This pass
rectangularised them: `tools/gfx_bar.py` scans the record for tiles carrying 8/9/10, groups
contiguous tiles into runs, and per run fills the bar rows (rows where at least half the run's
tiles carry ink) with a full 8px row of that row's modal ink colour, clearing stray 8/9/10 in
the same tiles' other rows. 43 tiles changed; four runs: 4 tiles (RENAME), 5 (ERASE cap),
20 (ERASE body), 2 + tail (END).

## The two dead ends, recorded so nobody re-pays them

- **Tilemap math**: `tools/p6_bgmap.py`'s mapBase/scroll did not decode against a live VRAM
  dump - reading the map at 0x18000 with scroll (184,184) gave all-zero cells for every bar
  row. Do not trust it for this layer; the atlas is staged verbatim and blitted at sub-tile
  offsets (pass 72's finding, re-confirmed).
- **VRAM chunky cluster at 0x580 with ROM copies at 0x35xxxx**: a red herring for the edit.
  The record at 0x3C20xx is the live source - proven below.

## The proof that the record is live: the zero-ink diff

Zeroed every 8/9/10 pixel in the record on a scratch ROM (`work/gfx/modesfix/zero.gba`,
throwaway), shot the same frame (f5300, route `options`), diffed against the baseline shot:
exactly three bands changed - y29-34 x64-126, y66-70 x60-203, y101-106 x60-94 - the three
on-screen bars, nothing else. Whatever the blit path is, the record feeds the screen 1:1.
(On-screen bar thickness is 5-6 px over 2-3 tile rows, so the layer blits with a vertical
scale; irrelevant to the fix - a straight tile-row bar blits straight.)

The small blue-green dash under the RENAME and END bars survives the zeroing: it is a
separate JP accent tile, not part of the strokes, and was left alone.

## Staging the fix

`gfx_bar.py --tsv` appended 43 rows to `patches/gfx_labels.tsv`; two gates caught the mistake
immediately (`test_shipped_stages_do_not_collide`, `test_no_stage_row_matches_neither_side_of_the_built_rom`):
pass 80 already ships rows at 39 of the 43 offsets, so appended rows double-wrote them.
Correct shape: merge - replace the existing rows' `new` with the straightened bytes (old
bytes stay JP, one writer per offset), keep the 4 offsets with no existing row as appended
rows. The merged build is byte-identical (sha1 `8842ffadb12ebff6b1ba11969b65a39a90ffcf04`)
to the append-then-rebuild attempt, which is the merge's regression check.

## Verification

- `tools/gfx_bar.py` dry run lists the runs, bar rows and modal colours before writing.
- Shot at f5300 after rebuild: three straight bars, stray pixels gone (`work/gfx/modesfix/fixed_crop.png`
  vs `base_crop.png`).
- `tools/check.py` 232 passed / 1 skipped; `tools/smoke.py` green on `8842ffad`.
- Battery re-run after the stage change (row in `docs/status.md`).