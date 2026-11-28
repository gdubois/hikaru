## Pass 73 (2026-11-28): the art-pass boot probes move into the package - atlasmap runs through the mGBA seam

### Scope
Pass 72 cost hours on two tool gaps: the Mesen-era `atlasmap` sweep (~4 min per window
band) never got re-run against the options band, and a tile-vs-screenshot colour pin
matched 0 of 113 tiles. Fix the tools where both games benefit: the shared package.

### Done
- **`probeboot` (package)**: one cold mGBA boot behind a route file, returned as a PIL
  image (~2 s/shot via `mgba_env`). The shared runner for the probes below.
- **`atlasmap` (package, replaces the repo tools)**: boot-probe tile map of a ROM window
  through that seam. Cut the window into 32 B tiles, binary-search which half of a
  candidate block moves pixels, credit each 32 B window with its screen box. The options
  band `0x3C2A40-0x3C2E30`: **122 windows, 7 probes, ~18 s, 121 credited** (old Mesen run:
  minutes, and its `am2.tsv` credited 104 rows with 86 partials). Partial-block bboxes are
  now flagged on stderr as origin HINTS - the true 8x8 origins come from the BG grid
  phase (window start + screen box mod 8), which is what `atlasgrid` resolves.
  Both repos' `tools/atlasmap.py` are thin wrappers (repo defaults, `--png` accepted as
  a no-op); live-proof: the shim on the 0x3C2A40 window returns 0 credited, matching the
  full map (the grid rows sit at `3C2A04 + 0x20k`, so that exact window is off-grid).
- **`zerowindow` (package)**: the first question of an art pass - does this ROM range
  paint the screen at all? Clean boot vs the window zeroed, per-band pixel diff. It
  reproduces pass 72's diagnosis (window `0x3C2044-0x3C2844` feeds the options band
  y16-111) in one 2-probe run; pass 72 ran without it.
- **`gfxpatch merge`**: `merge BASE STAGE OVERRIDE [--drop OFF] [-o TSV]` - override-wins
  merge with the OLD columns of STAGE rows REBASED on the base ROM (a painter run on
  patched scratch must not ship its scratch bytes as `old`, or every shipped row drift-
  fails; pass 72's band merge was exactly this bookkeeping). Guard: a row's `new` longer
  than `old` (pass-72's 5-byte hex typo) is refused. Pinned by
  `tools/tests/test_gfxpatch_merge.py` (rebase, drop, oversized row).
- **`gbagfx`**: `expand5`/`shot5` - emulators replicate-expand 5-bit channels
  (`v<<3 | v>>2`); `read_pal`'s `v*255//31` was off by one on most channels (the 0/113
  pin match). `shot5` compares an emulator shot to 5-bit colour data.
- **`shotpair` (package) + battery wiring**: JP-left/EN-right zoom stacks for
  adjudicating DIFF rows. Both repos' `qa_shots.py` write `<screen>_pair.png` (whole
  screen, x3) on any DIFF and print the path. Pinned by `tools/tests/test_shotpair.py`.
- **`gfx_labelbands` tile-origin guard (both repos)**: explicit `--tile OFF:X:Y` origins
  that cannot reach `--box` now `SystemExit` instead of silently rewriting nothing
  (pass 72's `OFF:0:0` clear passes). Extracted as `tile_list()`; 4 repo tests each in
  `tests/test_gfx_labelbands.py`.
- **Skill**: `platform-gba.md` gained the boot-probe attribution ladder (zero-window
  question first; grid-phase origins, not block bboxes) and the 5-bit replicate-expand
  rule; `graphics.md` gained the tile-crop origin rule; the `sys.argv`/re-exec trap got a
  `docs/skill-gotchas.md` entry in both repos.

### Trap paid
A wrapper that rewrites `sys.argv` before importing an `mgba_env` tool re-execs with the
REWRITTEN argv: `ensure_env` replays `sys.argv`, so the wrapper re-ran with package-style
arguments and died in argparse. Wrappers now pass the callee an argv list
(`atlasmap.main(argv)`; package `main(argv=None)` + `parse_args(argv[1:])` - `parse_args`
does not skip a prog name).

### Shared package
`gba-re-tools` `7523569` + `aac069a` + `3b62000` pushed to `origin/main`; package tests
green (68 passed / 1 skipped); README rows added for `atlasmap`, `probeboot`,
`shotpair`, `zerowindow` and the `merge` subcommand. This repo's `tools/atlasmap.py` and
`tools/gfx_labelbands.py` changed; `tools/README.md` rows updated. The submodule gitlink
bumps with this commit; `../hikaru2` gets the same tools + a pass entry.

### Verification
- package `pytest tools/tests` green; live: `zerowindow` band diff and `atlasmap` 122-
  window map on the options screen (hikaru, `--shot 5300`, route `options`); shim run
  matches the full map; `qa_shots.py` not re-run this pass (no build change - the pair
  pngs appear on the next battery).
