## Pass 79 (2026-11-29): the kana survivors are re-read tile by tile, and the montage tool moves into the package

The standing item was "re-run the JP-ink sweep + battery on the game-1 build for anything
overlooked". No bytes changed; the sweep was re-run and its residue adjudicated at the tile
level.

## What ran

- `python3 -X utf8 tools/kanahunt.py --only rom` on the current build (pass 76's, sha1
  `97a2121086f4384f605fde3d4866d97dbe6cf149`): the survivor set is byte-for-byte what
  `docs/re/kana-hunt.md` recorded - `gfx_matchlabels` 37, `gfx_panel` 41, `gfx_rankup` 24,
  `gfx_rankdown` 27, `gfx_plate` 10, `gfx_platedrop` 6, 205 outside any painted stage, every
  other stage 0. Tightening `--rom-classes` 3 -> 4 barely moves the counts, which is the
  proof that the keys are *fragment* shapes: bubble arcs and antialiased curves collide
  with kana fragments, no whole glyph does.
- `python3 -X utf8 tools/kanahunt.py --only rom --rom-classes 4` - same conclusion, kept in
  `work/gfx/g1hunt/`.
- The residue was montaged and read: `work/gfx/g1hunt/surv_all.png` (all patched-stage
  survivors), `surv_zoom2.png` (the nine ambiguous ones at 12x), `surv_other2.png` (the 205
  outside the stages). Every tile is an outline arc, a gradient fill, a dither/hatch cell or
  a lone stray pixel. Nothing in the set carries a glyph body.
- The battery + kana gate needed no re-run: the build is the one pass 77 verified green with
  the gate active, and pass 78 touched tooling only.

**Fix candidates from the re-run: 0.** The families the hunt still does not clear are
unchanged and already written down: the JP scene signage (chrome.md, unreachable, ruling 8),
the rank-up banner (no route reaches its spawn gate - issue #1, scratch-ROM proof only), and
the katakana keyboard panel (no shot, so 90 keys unmapped).

## Tool

`survview.py` - ROM + a `survivors.<stage>.hex` list -> one labelled montage per list, tiles
at 6x, colour 0 as background. It went into the **shared package** (`56eb937`,
`tools/shared/tools/survview.py`) because game 2's kana hunt writes the same lists; pinned
there by `tools/tests/test_survview.py` (4bpp nibble order, the ink ramp - colour 15 must
not render as the white background or the darkest ink disappears - and the sheet layout +
CLI exit). Both repos' README rows for `ss_disp`/`ss_obj`/`ss_save`/`ss_png2raw` were stale
about who calls them; corrected in the same package commit.

Submodule bump: `e6a390d` -> `56eb937`. This kills the `kana_ink.py` sibling-repo fallback
that `tools/kanahunt.py:67-72` was firing while the pointer lagged. Seam inventory
re-measured: unchanged (107 tools / 20 generic-classed / 87 game-bound, 35 tests / 15
asserting shipped addresses, 89 of 142 files juggling `sys.path`).
