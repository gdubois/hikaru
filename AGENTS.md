# Hikaru no Go (GBA) English translation — graphics finishing

Skill: translate-retro-game (`$SKILL` = `python3 tools/skill.py`). Read it before ROM, text or QA work.
Hard limit of 2 subagents at a time

## Commands (run from repo root)
- Build:    `python3 -X utf8 build.py`        -> `build/Hikaru no Go (English).gba` (checks `rom.sha1` first)
- Check:    `python3 -X utf8 tools/check.py`  (tests + lint; pre-commit hook runs this)
- Smoke:    `DOTNET_ROOT=$PWD/tools/dotnet python3 .agents/skills/translate-retro-game/scripts/emu.py "build/Hikaru no Go (English).gba" --out work/qa/smoke --route tools/routes/boot.txt --smoke` (always set DOTNET_ROOT for mesen on Linux)
- Reach a screen: `tools/mgba_run.py` with `--route tools/routes/<name>.txt` (routes:
  `boot`, `boot2menu`, `title`, `main`, `modes`, `menu*`, `name_*`, `options`, `archive`, `hub*`,
  `room_*`, `crt_record`, `record_*`, `freeplay*` (incl. `freeplay_side` = the in-match side panel, no key needed), `beg*`, `idle`, `match_*` (setup, tabs, dots, values,
  color, commits, ring, titles, setuppad, start = a live ranked 9x9 game), `rankup`/`rankup2`/`rankup3`,
  `win9_record` (the tuned win-by-resignation game, win at f30753), `rank_probe`, `multiplayer`).
  Mid-game scenes no key route reaches: save a state with `tools/mgba_state.py`, then
  `tools/mgba_warp.py ROM STATE --shot F` (looker only - a state freezes RAM, not ROM; confirm any
  edit with a cold route run). The rank banner is not a graphics problem: the result-card object table at
  `0x321E00` (16-byte records, art field = START pointer) holds the rank-UP bubble (`0x4FFAE4`-`0x500704`,
  shipped English, proven on screen by poking record art pointer `0x32212C`) and the rank-DOWN bubble
  (`0x500704`-`0x501324`). `bl 0xE440` writes `mode`/`val` at `0x02008780+8/+0xa`; `val` comes from
  `[0x02000023]`, unwritten in 43050 routed frames - a won game with no promotion shows no banner. See
  `docs/re/graphics.md` §Rank-up banner and closed issue #1.
- Release:  `python3 -X utf8 tools/bps.py make "rom/Hikaru no Go (Japan).gba" "build/Hikaru no Go (English).gba" dist/NAME.bps` (self-verifying; never publish without the user)
- Probe: `LD_PRELOAD=$PWD/tools/mgba-build/mgba-shim.so python3 tools/mgba_run.py ROM --frames N --route tools/routes/X.txt --shot F --probe F --dump vram:0:98304=v.bin --dump palette:0:1024=p.bin` then `tools/vramfind.py v.bin ROM`, `tools/blobs.py p.bin ROM` (`emu.py` is for `--smoke` only; every python mGBA tool needs that `LD_PRELOAD` - see `tools/README.md`)
- Sweep cost: `tools/mgba_sweep.py` ~2 s per window at `--step 0x2000` (whole ROM in ~40 min), 4-8 s at `--step 0x20` - read `docs/re/graphics.md` first: some ranges are unloaded at that frame and sweep to nothing. `tools/sentinel.py` maps many windows per boot when you need exact screen boxes.
- Screen battery (drawn text): `python3 tools/qa_shots.py` shots every routed screen on the base JP ROM and the build, printing SAME/DIFF. `jp_left.py` only sees text tables, so a SAME screen still needs its shot read for Japanese drawn art. `work/qa/battery.log` is a stale artifact (gitignored) - re-run the battery after any route or stage change and read the whole set of rows.

## Paths
- Base ROM: `rom/Hikaru no Go (Japan).gba` (gitignored; SHA-1 `a96299f5…3e65af` in `rom.sha1`). Emulator: `tools/mesen/` (MesenQA .AppImage extracted to `squashfs-root/`, `Mesen.exe` symlink → `squashfs-root/AppRun`) + vendored runtime `tools/dotnet/` (dotnet 10.0.15). Set `DOTNET_ROOT=$PWD/tools/dotnet` for every mesen run.
- Text: already translated upstream (v0.3) and pinned as `patches/hikago_v0.3_text.bps` — build applies it. Don't re-extract text unless fixing a text bug.
- Upstream source of truth: `docs/re/hikago/` — `hikago.xml` (every string + its pointer address), `graphics/*.bmp` (their redrawn scene labels), `menu.act`.
- Project scope: REDRAW GRAPHICS TEXT (titles, menus, banners, scene labels, credits) that v0.3 left in Japanese.
- Glossary: `glossary.md`. Tool map: `tools/README.md` (names are what they do; `docs/re/*` and old `docs/status.md` sections cite the pre-rename pass-prefixed names - the pre-rename list at the bottom of `tools/README.md` maps them). RE notes: `docs/re/README.md`. Decisions: `docs/decisions.md`. Fonts/licences: `docs/fonts.md`. Tool traps already paid for: `docs/skill-gotchas.md`. Status: `docs/status.md`.
- Every text target in one place: `docs/text-index.tsv` (view: `docs/text-index.md`). `tools/textindex.py --check` cross-checks it against the shipped `patches/gfx_*.tsv` stages (pytest-gated); `--todo` lists open targets with ranges/notes; record a probe finding with `--found ID --ranges ... --status ...` (a write that breaks the contract is rolled back).

## Rulings
- Edit source files only with the file-edit tool; scripts here read/analyse, never sed/heredoc rewrites.
- Names/terms follow the v0.3 patch (honorifics kept); see glossary.
- Graphics text is in scope: all of it redrawn to English.
- Pre-approved run: continue through phase checkpoints, report at the end; update `docs/status.md` at every phase end.
- Never push/publish without the user's say-so.
- Max 2 subagents running at once; queue further slices in `docs/status.md` and dispatch as slots free.
- A live subagent never runs `build.py`, never writes `build/`, never runs `tools/qa_shots.py` - it proves
  its work on a scratch ROM (`--scratch work/gfx/pNN/scratch.gba`) and on-screen shots through `mgba_run.py`.
  The coordinator owns the build, the battery, smoke and the BPS, so no build ever mixes proven and
  unproven stages.
- Keep analysis code: anything reusable goes into `tools/` and gets committed (see
  `tools/gfx_unstage.py`, `tools/gfx_strippng.py`); never delete a probe once it answered a
  question - the next strip needs it again.

## Status
`docs/status.md` starts with a `## Resume here` block - read that first: pushed HEAD, the verified build
and patch shas, index counts, in-flight slices with their file sets, standing rules, next steps. The rest of
the file is the append-only pass log. Rewrite the `Resume here` block at the end of every session (or every
phase end), and never edit the log sections below it except to correct a fact.
