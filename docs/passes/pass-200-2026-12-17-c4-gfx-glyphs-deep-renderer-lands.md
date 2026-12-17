## Pass 200 - 2026-12-17 c4 gfx glyphs deep renderer lands

Slice: architecture candidate C4 from the 2026-12-17 review - one deep glyph module behind
the gfx painter family instead of codec knowledge re-derived at ~18 painter call sites.

- Landed `tools/gfx_glyphs.py` (main repo on purpose: the submodule push gate plus a
  parallel agent in tools/shared made shared placement an integration risk this pass;
  the seam verdict stays with the coordinator in docs/re/tool-seam.md). Interface:
  canvas + text + style in, ink out. Owns font-table lookup (`glyph`/`glyph_size`/
  `text_width`, charset miss exits with the family message), ink-index derivation
  (`edge_index`, the pass-87 3px-face rule), planar-vs-chunky 4bpp codec and nibble
  order (`decode_strip`/`encode_strip`, `tile_nibbles`/`tile_bytes` fronting gbagfx),
  cell/pitch arithmetic (`tile_xy`, `fit`).
- Migrated the three review-named leak painters: gfx_barwords, gfx_bubbles,
  gfx_matchlabels. Their inline decode/encode/nibble loops, per-line fit search and
  outline body-painting now ride `GG.*`; bubbles/matchlabels re-export `tile_xy`
  (noqa) to keep the gfx_strippng duck-type surface.
- Proof: all three stages regenerated in place from the base JP ROM - `git diff --stat --
  patches/` and `git status --short -- patches/` both empty (byte-identical).
  tests/test_gfx_glyphs.py: 11 tests (low-nibble-left round-trips, pass-35
  planar-vs-chunky non-interchangeability, real-ROM strip round-trips over all 81 strips,
  full draw->encode->decode over real bubble art, pitch/fit vs real faces, edge_index
  rule, missing-glyph exit, and a parametrized CLI-vs-checked-in-bytes regression per
  migrated painter). `python -X utf8 tools/check.py`: 557 passed / 12 skipped.
  Coordinator re-verified the commit, the empty patches diff and the test file.
- Finding B53 (not a bug, a constraint): the 投了します bubble's measured blocks genuinely
  overlap (tiles 0-4 vs 48-52 claim x86-118 @ y141, 5 duplicate coords). Whole-strip byte
  identity is impossible there because the painter's output replaces the loser's art -
  shipped behavior, preserved. The round-trip test asserts per-uniquely-claimed-tile
  identity + canvas stability; its docstring carries the reason.
- Remaining migration targets (follow-up pass; filter the RE probes - AGENTS.md forbids
  deleting probes): gfx_begpage (largest leak), gfx_marquee, gfx_tabsheet, gfx_tabs,
  gfx_bandtext, gfx_bar, gfx_platedrop, gfx_platemap, plus font-table-only consumers
  gfx_labels, gfx_labelpaint, gfx_panel, gfx_plate, gfx_atlas_text. gfx_gridlines /
  gfx_cellmap / gfx_nibbles are probes, not painters.
- Commit: a7c37b1 (6 files, +357/-107). Not pushed: push is user-gated.