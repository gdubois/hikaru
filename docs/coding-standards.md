# Coding standards - read at review, not at implementation

The gate is `python3 -X utf8 tools/check.py` (pytest, ~40 s; the index and stage lints ride inside it).
`tools/hooks/pre-commit` runs it on every commit that touches anything but `.md`/`.txt`; the hook only
reaches a clone once that clone has run `git config core.hooksPath tools/hooks`. Rules below are either
backed by that gate - named in parentheses, so a reviewer checks the check exists - or are judgement
calls the reviewer makes. Nothing here is a style preference the suite does not enforce.

## The patch is the product

- Every byte that reaches a shipped ROM arrives through a stage TSV in `patches/`, listed in
  `build.py`'s `GFX_STAGES`, registered as a row in `docs/text-index.tsv`. Art edited any other way is a
  local experiment, not a patch (`test_stage_shape`, `test_gfx_stagescan`, `test_textindex`,
  `test_audit`).
- A stage row is `decimal_offset<TAB>old_hex<TAB>new_hex`, equal hex lengths, `old_hex` copied out of the
  ROM the stage applies to - never out of an earlier stage's output. Drift fails the build with the offset
  named (`build.py:50`).
- Scratch ROMs live in `work/gfx/pNN/`; only `build.py` writes `build/`, and it records the image's sha1
  beside it. `tools/qa_shots.py` refuses to print rows for an image that changed under it or that
  `build.py` did not make - a QA set shot across two builds looks exactly like a QA set shot across one.
- A poked ROM (`tools/applypoke.py`) is a looker: it proves what a record would draw, never that the game
  selects it. Say which of the two a claim rests on.
- On-screen proof is a cold route run (`tools/mgba_run.py --route tools/routes/<name>.txt`) plus the pair
  sheet: the JP control shot and the EN build shot of the same frame, in `docs/re/graphics/`. A savestate
  warp freezes RAM, not ROM, so it never proves a stage.

## Rendered-text proof

- VRAM and byte-level checks never close a rendering bug (user rule 2026-12-17, mirrored in
  AGENTS.md as "VRAM is not a test"). Proof = a key route that cold-boots to the surface, per-step
  emulator frames driven through it, and an LLM vision read of EVERY step shot. A repro counts
  only when the route drives the surface and the vision read names the broken step; a fix counts
  only when the same route re-reads clean end to end. Save-state warps (`tools/mgba_warp.py`) are
  triage lookers, never proof. Reviewer: a rendered-text change without a routed per-step vision
  read is not reviewed, it is bounced.

## Python under `tools/`

- No venv, no manifest, no package installs: stdlib plus numpy and PIL on the machine's interpreter, run
  as `python3 -X utf8 tools/x.py ARGS`. `-X utf8` is not decoration - the default console codec eats
  Japanese.
- Anything that imports the mGBA bindings calls the shared package's boot seam first:
  `sys.path.insert(0, os.path.join(TOOLS, "shared", "tools"))`, then
  `from mgba_env import ensure_env` + `ensure_env()` - it puts the vendored build on `sys.path` and
  re-execs with `tools/mgba-build/mgba-shim.so` preloaded. `parse_pokes`/`poke` from the same module
  are the one `--poke` grammar and RAM writer (`docs/re/tool-seam.md`). Mesen runs go through
  `tools/smoke.py` for the same reason (`DOTNET_ROOT`).
- Scripts analyse; the file-edit tool owns repo sources. The pre-commit NUL check catches an escape that a
  shell rewrite mangled, and rejects staged ROM/savestate images.
- Second use promotes a helper into `tools/`: one line in `tools/README.md`, and a pytest whenever the
  logic could go wrong without the suite noticing. Probes stay checked in - the next strip reuses them.
- No formatter, line-length limit or type-check gate: none has ever run on this tree (ruff reports ~1063
  findings against a codebase that has never had it wired, and mypy no config), so a diff is not judged
  against them. Match the file you are in: docstring first line says what the tool does, then a usage
  block, then the reason the obvious approach fails.

## Judgement calls, and who owns them

- One fact, one place: the index row owns a target's status, `docs/re/*` owns the measurement, the Resume
  block in `docs/status.md` owns what is in flight. A doc that a later pass superseded gets a superseded
  banner at its head - readers reach old RE notes by offset citation.
- Copy follows `glossary.md` letter-for-letter and the rulings in `docs/decisions.md`; abbreviating to fit
  a box is a flagged decision, not a translator's discretion. See `docs/reviewer-brief.md` for the
  graphics-copy review pass.
- A pass is done when its rows are registered, its stage re-paints from committed inputs inside the suite,
  and its pair sheets read clean; "the shot looked right" is not a criterion.
