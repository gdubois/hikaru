# Hikaru no Go (GBA) English translation — graphics finishing

Skill: translate-retro-game (`$SKILL` = `python3 tools/skill.py`). Read it before ROM, text or QA work.
Hard limit of 2 subagents at a time

## Commands (run from repo root)
- Build:    `python3 -X utf8 build.py`        -> `build/Hikaru no Go (English).gba` (checks `rom.sha1` first)
- Check:    `python3 -X utf8 tools/check.py`  (tests + lints, ~40 s; `tools/hooks/pre-commit` runs it - a fresh clone needs `git config core.hooksPath tools/hooks` once)
- Smoke:    `python3 -X utf8 tools/smoke.py`  (no flags: it fills in `--out work/qa/smoke --route
  tools/routes/boot.txt --smoke` itself and reads any flag as the ROM path; Mesen through
  `tools/mesen/mesen`, `DOTNET_ROOT` set to the vendored `tools/dotnet`)
- Reach a screen: `tools/mgba_run.py` with `--route tools/routes/<name>.txt`.
  `ls tools/routes/` for the set - a route file is the key sequence, read it before trusting its name.
  The ones that bite: `freeplay_side` (in-match side panel, no key needed), `match_start` (a live ranked
  9x9 game), `win9_record` (the tuned win-by-resignation game, win at f30753), `rank_probe`,
  `multiplayer`.
  Mid-game scenes no key route reaches: snapshot a route with `tools/shared/tools/ss_save.py ROM
  --route R --shot F --out S`, then `tools/mgba_warp.py ROM S --shot F` (looker only - a state
  freezes RAM, not ROM; confirm any edit with a cold route run).
  A rank banner needs a rank *transition*, not just a win: `rankup*.txt` wins
  and still shows none - the result-card object table at `0x321E00` picks the bubble, and the value it
  reads is never written anywhere in a routed tour. `docs/re/graphics.md` §Rank-up banner, closed issue #1.
- Release:  `python3 -X utf8 tools/shared/tools/bps.py make "rom/Hikaru no Go (Japan).gba" "build/Hikaru no Go (English).gba" dist/NAME.bps` (self-verifying; never publish without the user)
- Release driver: `python3 -X utf8 tools/release.py vX.Y.Z` runs the whole chain - check -> smoke -> bps
  make -> re-apply-to-base compare -> notes sha1 gate - and stops before `gh release create` unless
  `--yes`; publishing still needs the user's say-so. The manual bps line below is what it runs.
- Visual proof: after any rendered-text change, READ the shot with vision; a SAME/DIFF battery row
  proves change, never correctness (speaker colour, glyph tops). Pair-sheet protocol:
  `docs/reviewer-brief.md`. The skill's `qa_gate.py` needs a `work/qa/**/manifest.tsv` this repo does
  not ship - here the gates are check.py + smoke + battery + screencheck.py.
- Probe: `python3 tools/mgba_run.py ROM --frames N --route tools/routes/X.txt --shot F --probe F --dump vram:0:98304=v.bin --dump palette:0:1024=p.bin` then `tools/vramfind.py v.bin ROM`, `tools/shared/tools/blobs.py p.bin ROM` (`emu.py` is for `--smoke` only)
- **VRAM is not a test (user rule, 2026-12-17)**: byte/VRAM-level checks never close a rendering
  bug. Every text surface is proven on the real emulator render: a key route that cold-boots to
  the surface, per-step frames driven through it, and an LLM vision read of EVERY step shot (not
  a SAME/DIFF row, not a VRAM dump, not a single final frame). A repro counts only when a route
  drives the surface and the vision read names the broken step; a fix counts only when the same
  route re-reads clean end to end. Save-state warps (`tools/mgba_warp.py`) are lookers for
  triage, never proof.
- Sweep cost: `tools/mgba_sweep.py` ~2 s per window at `--step 0x2000` (whole ROM in ~40 min), 4-8 s at `--step 0x20` - read `docs/re/graphics.md` first: some ranges are unloaded at that frame and sweep to nothing. `tools/sentinel.py` maps many windows per boot when you need exact screen boxes.
- Screen battery (drawn text): `python3 tools/qa_shots.py` shots every routed screen on the base JP ROM and the build, printing SAME/DIFF under a header naming each image's sha1 - it refuses to print rows for an image that changed mid-run or that `build.py` did not make. `jp_left.py` only sees text tables, so a SAME screen still needs its shot read for Japanese drawn art. `work/qa/battery.log` is a stale artifact (gitignored) - re-run the battery after any route or stage change and read the whole set of rows.

## Paths
- Base ROM: `rom/Hikaru no Go (Japan).gba` (gitignored; SHA-1 `a96299f5…3e65af` in `rom.sha1`). Emulator: `tools/mesen/` (MesenQA .AppImage extracted to `squashfs-root/`, `Mesen.exe` symlink → `squashfs-root/AppRun`) + vendored runtime `tools/dotnet/` (dotnet 10.0.15). Set `DOTNET_ROOT=$PWD/tools/dotnet` for every mesen run.
- Text: already translated upstream (v0.3) and applied as `patches/hikago_v0.3_text.bps` — build applies it. Don't re-extract text unless fixing a text bug.
- Untracked inputs, purged from history 2026-11-25 (upstream's files and screenshots of the game): `patches/hikago_v0.3_text.bps`, `patches/upstream/`, `docs/re/hikago/`, `docs/re/graphics/`, `docs/re/refs/`, `tools/plate_base.png`, `tools/fonts/`. Fetch/verify/sha1s: `docs/re/upstream.md`. Never commit or `git add -f` these; gates skip when they are absent.
- Project scope: REDRAW GRAPHICS TEXT (titles, menus, banners, scene labels, credits) that v0.3 left in Japanese.
- Pipeline nouns: `docs/re/vocabulary.md` - one line per noun (stage TSV, cell, band, slot, charbase, plate, op stream, pin, falsified, ...); glossary is translation terms, tools/README is tools.
- Glossary: `glossary.md`. Tool map: `tools/README.md` (names are what they do; `docs/re/*` and old `docs/status.md` sections cite the pre-rename pass-prefixed names - the pre-rename list at the bottom of `tools/README.md` maps them). RE notes: `docs/re/README.md`. Decisions: `docs/decisions.md`. Fonts/licences: `docs/fonts.md`. Tool traps already paid for: `docs/skill-gotchas.md`. Status: `docs/status.md`.
- Tool layer (ruling 31, extraction pass landed 2026-11-25; the seam came home 2026-11-26): submodule
  `tools/shared` -> `github.com/gdubois/gba-re-tools` — the contract (ROM is always an argument, game tables
  come from the caller, tests asserting a shipped address stay with the game) lives in that repo's README;
  **this repo's seam inventory and its per-tool stay verdicts are `docs/re/seam.tsv` +
  `docs/re/tool-seam.md`**, re-measured from this repo's root with
  `python3 -X utf8 tools/shared/tools/coupling.py --tsv > docs/re/seam.tsv`.
  `tools/shared/tools/` holds the game-agnostic tools (called `tools/shared/tools/<name>.py ROM ...`;
  `ls tools/shared/tools/*.py` is the authoritative list - 57 files as of 2026-12-14) and their logic
  tests; repo tools reach them with `sys.path.insert(0, os.path.join(TOOLS, "shared", "tools"))`,
  and every mGBA runner calls that package's `ensure_env()` (the boot seam) above the bindings, taking the
  `--poke` grammar from the same module.
  17 generic-classed tools stayed here on purpose (gate tools, `rankprobe.py`, and the tools that import a
  repo-bound helper) - list and reasons in `docs/re/tool-seam.md`. Measured at the seam pass (snapshot; the
  tree has grown since - re-measure with `coupling.py --tsv`): 104 tools, 17 generic, 86 of 136 files
  juggle `sys.path`.
- Review standards: `docs/coding-standards.md` (read at review, not at implementation); the graphics-copy review pass: `docs/reviewer-brief.md`.
- Every text target in one place: `docs/text-index.tsv` (view: `docs/text-index.md`). `tools/textindex.py --check` cross-checks it against the shipped `patches/gfx_*.tsv` stages (pytest-gated); `--todo` lists open targets with ranges/notes; record a probe finding with `--found ID --ranges ... --status ...` (a write that breaks the contract is rolled back).

## Rulings
- Edit source files only with the file-edit tool; scripts here read/analyse, never sed/heredoc rewrites.
- Names/terms follow the v0.3 patch (honorifics dropped, decisions #3); see glossary. Copy rules: `tools/shared/TRANSLATION-RULES.md` **FINAL 14-rule set, binding incl. shipped strings** (Western name order, fitting ladder, mixed-case sentences, class consistency; decisions.md 32/33/34; bulk compliance pass queued in status.md).
- Graphics text is in scope: all of it redrawn to English.
- Pre-approved run: continue through phase checkpoints, report at the end; update `docs/status.md` at every phase end.
- Never push/publish without the user's say-so.
- Max 2 subagents running at once; queue further slices in `docs/status.md` and dispatch as slots free.
- A live subagent never runs `build.py`, never writes `build/`, never runs `tools/qa_shots.py` - it proves
  its work on a scratch ROM via `build.py --scratch work/gfx/pNNN/scratch.gba` (the flag landed in
  16058fc; before it, OUT was hardcoded and a verbatim scratch run clobbered `build/` - history in
  `docs/skill-gotchas.md`) - and on-screen shots through `mgba_run.py`.
  The coordinator owns the build, the battery, smoke and the BPS, so no build ever mixes proven and
  unproven stages. A **stage-TSV change** needs the coordinator to run `build.py` from the subagent's
  worktree *before* it commits - `test_no_stage_row_matches_neither_side_of_the_built_rom` reads the
  built ROM, so a fresh `new` byte fails until then: the subagent pings `agent://Main` "commit point",
  waits, then commits code + TSV + tests + entry as one green commit.
- Keep analysis code: anything reusable goes into `tools/` and gets committed (see
  `tools/gfx_unstage.py`, `tools/gfx_strippng.py`); never delete a probe once it answered a
  question - the next strip needs it again.

## Status
`docs/status.md` is the standing state only (Resume here / Done / In progress / Next / Open bugs, plus the
Pass log list) - read it whole. The pass log is one file per entry in `docs/passes/`: find an entry with
`grep -rn "pass 49" docs/passes/`. Rewrite the `Resume here` block at the end of every session (or phase
end); add an entry as a new file plus its line in the list (`tools/splitstatus.py --check` is pytest-gated),
and never edit an old entry except to correct a fact.
- Pass entries record dead measurements and dead leads: consult `docs/passes/` before re-probing
  anything a prior pass already measured (the apex hunt re-ran three dead probes across passes).
