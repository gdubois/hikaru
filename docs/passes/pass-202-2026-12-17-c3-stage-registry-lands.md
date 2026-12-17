## Pass 202 - 2026-12-17 c3 stage registry lands

Slice: architecture candidate C3 from the 2026-12-17 review - the gfx stage pipeline's one
fact (which stage TSVs apply, in which order) was held in five places: build.py's
hardcoded GFX_STAGES tuple (order is positional source text), gfx_stagescan re-deriving
order+overlap from that tuple, test_stage_shape gating "every patches/*.tsv wired" by
parsing the tuple out of build.py's source, ruling 45's prose, and the commit-point
protocol.

- Landed `tools/stages.py` (main repo): 36 `Stage(path, owner, constraint)` rows with
  per-stage provenance (TSV headers / pass docs), the fold-chain constraint
  cap7 -> beg -> ring, and a ruling-45 note on cap7; `validate()` schema check;
  `stage_paths()` as the one reader interface. No source-text parsing anywhere.
- `build.py` became a thin driver: CLI, --scratch, check_rom, text chain and sha1 gate
  unchanged; the apply loop and its three gates (drift assert, length assert, write-range
  gate) moved verbatim into `apply_gfx_stages(rom, stage_list)`. The registry is loaded by
  path via importlib (no sys.path hand-roll - test_boot_convention respected).
- Consumers converted: gfx_stagescan (stage_order()), audit (gfx_stages()),
  test_stage_shape, the test_gfxpatch wiring test, test_nameentry_plate_rootcause (the
  cave-dropped pin now reads the registry), test_cave_map comment. `tools/buildstages.py`
  (the ast-parser of build.py's tuple) deleted.
- Proof: registry order == the frozen pre-refactor tuple, programmatic compare against
  `git show 752c209:build.py`'s GFX_STAGES (ast-parsed): 36 == 36 exact. In-suite apply
  parity: the chain rebuilt under work/gfx/c3/scratch.gba with bps+text2 themselves, frozen
  list and registry through the same apply_gfx_stages -> identical bytes, with a non-vacuity
  assert (frozen != chain). stagescan stdout parity: HEAD worktree vs working tree
  byte-identical ("2506 stage rows, 0 collisions"), diff clean. Coordinator proof beyond
  the contract: build.py re-run post-refactor -> sha1 696539ff4f6713fcdbea881d7bbd0293f9c23653,
  identical to the pre-refactor build; targeted tests 18/18 (test_stages, test_stage_shape,
  test_gfxpatch); patches/ and text/ byte status empty. tests/test_stages.py: registry order
  pinned against the frozen tuple, fold-chain constraints pinned, 6 malformed-row variants
  rejected with the offending row named, in-process apply parity.
  `python -X utf8 tools/check.py`: 576 passed / 16 skipped, twice pre-commit and green in
  the hook at commit.
- Notes / dead ends: one mid-work full-suite failure was C2's in-flight test_session.py
  (their file, mid-edit), and one parity-test flip was a concurrent-suite race on the
  fixed work/gfx/c3/scratch.gba path - standalone the parity test is green; if concurrent
  suites become routine, move the chain to tmp_path. The text chain (bps/extend/inserts)
  stays in build.py - scope was the gfx stage list only.
- Commit: de8603b (11 files, +381/-93). Not pushed: push is user-gated.