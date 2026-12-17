## Pass 203 - 2026-12-17 c2 session seam lands

Slice: architecture candidate C2 from the 2026-12-17 review - the emulator runners each
re-derive boot/capture machinery, and every repro agent hand-writes the step-shot loop the
vision rule demands.

- Landed `tools/session.py` (main repo, same submodule-push rationale as C3/C4/C5): `Session`
  - route -> per-step frames (`run(shots, regions, stop, on_step, fill)`), window -> sweep and
    state -> warp riders; the ONE per-step capture hook `on_step`; `shot_path`/
    `capture_shot` as the single frame-PNG naming rule; `plan_of`/`KEYS`/`Frame`/
    `run_route`/`region_bytes` beside it.
- Adapters: mgba_run (main() drives Session.run(on_step=...); pokes/finds/dumps/probes/
  --find/--shot all ride the hook; stays the re-export seam for ~40 probes), mgba_sweep and
  mgba_warp (import swap + capture_shot), qa_shots (rename rides session.shot_path; qa_tour
  import deferred into main() so a plain import never trips the shim re-exec), smoke
  (rewritten around smoke(rom=DEFAULT, run=subprocess.run) pinning the Mesen invocation
  contract; output format untouched).
- Agent proof: WSL parity harness work/parity/c2/parity.sh vs a HEAD snapshot -
  boot.txt (540f, shots 360/420/540) + freeplay_side.txt (18700f, 42 span-end shots) +
  warp bonus: stdout, stderr and every shot PNG byte-identical old vs new. Two regressions
  caught en route and fixed: run() had bound the software renderer unconditionally (old
  main bound only with --shot) - conditional bind restored the no-shot simulation
  (test_mgba_state roundtrip 2754 -> 0 bytes differ); missing shot_path re-export.
- Coordinator re-verification of the banned-for-agent surfaces (WSL, the literal gate
  environment): tools/smoke.py exit 0, "smoke ok: final frame has content"; the full
  21-screen battery run on the current tree and on a clean de8603b worktree (rom dumps +
  untracked v0.3 bps + mgba-build + tools/shared symlinked in) - normalized stdout logs
  identical AND the 37 battery-listed PNG sha1s identical; Windows `check.py` 576 passed /
  16 skipped; test_session.py 9 passed / 5 clean skips on Windows.
- Pre-existing reds proven NOT C2: stashed-agent-files clean-HEAD proof by the agent,
  re-confirmed by the coordinator running the same three files under WSL+shim in BOTH
  trees - identical results (2 failed, 19 passed, 5 errors): test_gfx_beg_oam_hook x5
  ERROR (tools/build_beg_oam_hook.py:200 asserts "bl target wrong: 0x8072674"),
  test_screencheck apex pass, test_nameentry byte0. WSL without LD_PRELOAD is red at
  baseline too (test_mgba_state collection ImportError; test_vision_gate xdist crash).
- Worktree hygiene: the parity worktree was removed after the diff; leftovers under
  work/parity/c2/pre (untracked agent dot-dirs) deleted; work/parity/c2/ keeps the
  agent's parity sets and harness (gitignored).
- Commit: c847ce4 (7 files, +575/-214). Not pushed: push is user-gated.