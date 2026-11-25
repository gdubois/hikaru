## Retro pass (2026-11-25): the harness, not the art

No ROM byte changed: an environment pass over the traps this repo keeps paying for.

- `tools/mgba_env.py`: every python entry point that touches the mGBA bindings (`mgba_run.py`,
  `mgba_sweep.py`, `mgba_warp.py`, `mgba_state.py`, `sentinel.py`, `gfx_present.py`, ...) now does
  `import mgba_env` first. It re-execs with `tools/mgba-build/mgba-shim.so` prepended to `LD_PRELOAD` when
  the `RdReadReaderSymbols` stubs are absent, so the prefix AGENTS.md used to demand cannot be forgotten
  halfway through a probe. `tools/README.md` and the AGENTS Probe line dropped the prefix.
- `tools/smoke.py`: Mesen boot + smoke with `DOTNET_ROOT` set to the vendored `tools/dotnet`, so the smoke
  command is one line and the runtime path lives in one file.
- Build identity: `build.py` writes `build/.sha1` beside the image; `tools/qa_shots.py` prints both images'
  sha1s in its header, stamps the pair it shot, refuses an image that changed mid-battery, and exits
  non-zero on an image whose sha disagrees with `build/.sha1`. A 26-row battery shot across two builds reads
  exactly like a clean one - that is how close pass 63's `SAME` rows came to being believed. Proved both
  ways: a clean run prints the recorded sha; a scratch copy with its header poked makes the tool exit 1
  naming the mismatch.
- New gate `tests/test_stage_shape.py` (no ROM, so CI can run it): every `patches/*.tsv` is listed in
  `build.py`'s `GFX_STAGES`, no stage carries CRLF, and every row is `decimal<TAB>hex<TAB>hex` with equal
  hex lengths. `gfx_stagescan.rows()` skips a short row instead of failing it, so a dropped tab used to
  just paint less than the stage claims.
- `docs/coding-standards.md` rewritten against the gates this repo actually runs - every rule names its
  check, and no formatter, line-length or type gate is claimed (ruff/mypy have never run on this tree).
  `docs/reviewer-brief.md` written from the skill asset for graphics copy; the `.codex` and `.opencode`
  reviewer briefs now point at it instead of the pairs-file and story briefs this project never used.
- `docs/status.md` split: the standing state stays (155 KB -> 27 KB) and the 56 pass-log entries became one
  file each under `docs/passes/`, listed under `## Pass log`. `tools/splitstatus.py` refuses to rewrite
  status.md unless reassembly is byte-identical (checked: head + the 56 files == the old file), a re-run is
  a byte-identical no-op, and `tests/test_statussplit.py` fails if a file goes missing, goes unlisted, or a
  log section creeps back into status.md.

- `.github/workflows/check.yml`: pytest on a checkout (`pip install pytest numpy pillow`). The ROM-free dry
  run - a copy without `rom/`, `build/` or `work/` - failed 8 tests that open the gitignored ROM or the
  built image with no guard at all: two in `tests/test_gfx_begpage.py`, four twin-canvas comparisons in
  `tests/test_gfx_matchlabels.py`, both in `tests/test_scriptmap.py`. They now skip the way
  `test_gfx_panel.py` already does (`jp_rom_bytes()` per test, module-level skip for scriptmap): the
  ROM-free run is 84 passed / 25 skipped / 0 failed, and on this machine those same 14 tests still run and
  pass. So CI runs the patch-shaped gates, and nothing in the suite can quietly stop running here.
