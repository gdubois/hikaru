# Hikaru no Go (GBA) English translation — graphics finishing

Skill: translate-retro-game (`$SKILL` = `python3 tools/skill.py`). Read it before ROM, text or QA work.
Hard limit of 2 subagents at a time

## Commands (run from repo root)
- Build:    `python3 -X utf8 build.py`        -> `build/Hikaru no Go (English).gba` (checks `rom.sha1` first)
- Check:    `python3 -X utf8 tools/check.py`  (tests + lint; pre-commit hook runs this)
- Smoke:    `DOTNET_ROOT=$PWD/tools/dotnet python3 .agents/skills/translate-retro-game/scripts/emu.py "build/Hikaru no Go (English).gba" --out work/qa/smoke --route tools/routes/boot.txt --smoke` (always set DOTNET_ROOT for mesen on Linux)
- Reach a screen: `tools/mgba_run.py` with `--route tools/routes/<name>.txt` (routes:
  `boot`, `title`, `main`, `main2/main3`, `modes`, `menu1-5`, `name_entry`, `name_*`,
  `options`, `archive`, `hub_*`, `freeplay*`, `match_tabs`, `p16_*`). There is **no** warp
  script in this repo (`tools/debug/warp.lua` does not exist) - mid-game scenes such as
  the rank-up banner still need one before they can be screenshotted. See issue #1.
- Release:  `python3 -X utf8 tools/bps.py make "rom/Hikaru no Go (Japan).gba" "build/Hikaru no Go (English).gba" dist/NAME.bps` (self-verifying; never publish without the user)
- Probe:    `python3 tools/mgba_run.py ROM --frames N --route tools/routes/X.txt --shot F --probe F --dump vram:0:98304=v.bin --dump palette:0:1024=p.bin` then `tools/p6_vramfind.py v.bin ROM`, `tools/p6_blobs.py p.bin ROM`, `tools/p6_montage.py` (`emu.py` is for `--smoke` only)
- Sweep cost: `tools/mgba_sweep.py` ~3 s per window at `--step 0x2000`, 4-8 s at `--step 0x20` - a 30 KB range at fine step is ~40 min, so read `docs/re/graphics.md` first: some ranges are unloaded at that frame and sweep to nothing.
- Screen battery (drawn text): `python3 tools/qa_shots.py` shots every routed screen on the base JP ROM and the build, printing SAME/DIFF. `jp_left.py` only sees text tables, so a SAME screen still needs its shot read for Japanese drawn art.

## Paths
- Base ROM: `rom/Hikaru no Go (Japan).gba` (gitignored; SHA-1 `a96299f5…3e65af` in `rom.sha1`). Emulator: `tools/mesen/` (MesenQA .AppImage extracted to `squashfs-root/`, `Mesen.exe` symlink → `squashfs-root/AppRun`) + vendored runtime `tools/dotnet/` (dotnet 10.0.15). Set `DOTNET_ROOT=$PWD/tools/dotnet` for every mesen run.
- Text: already translated upstream (v0.3) and pinned as `patches/hikago_v0.3_text.bps` — build applies it. Don't re-extract text unless fixing a text bug.
- Upstream source of truth: `docs/re/hikago/` — `hikago.xml` (every string + its pointer address), `graphics/*.bmp` (their redrawn scene labels), `menu.act`.
- Project scope: REDRAW GRAPHICS TEXT (titles, menus, banners, scene labels, credits) that v0.3 left in Japanese.
- Glossary: `glossary.md`. RE notes: `docs/re/README.md`. Decisions: `docs/decisions.md`. Fonts/licences: `docs/fonts.md`. Status: `docs/status.md`.
- Every text target in one place: `docs/text-index.tsv` (view: `docs/text-index.md`). `tools/textindex.py --check` cross-checks it against the shipped `patches/gfx_*.tsv` stages (pytest-gated); `--todo` lists open targets with ranges/notes; record a probe finding with `--found ID --ranges ... --status ...` (a write that breaks the contract is rolled back).

## Rulings
- Edit source files only with the file-edit tool; scripts here read/analyse, never sed/heredoc rewrites.
- Names/terms follow the v0.3 patch (honorifics kept); see glossary.
- Graphics text is in scope: all of it redrawn to English.
- Pre-approved run: continue through phase checkpoints, report at the end; update `docs/status.md` at every phase end.
- Never push/publish without the user's say-so.
- Max 2 subagents running at once; queue further slices in `docs/status.md` and dispatch as slots free.
- Keep analysis code: anything reusable goes into `tools/` and gets committed (see
  `tools/gfx_unstage.py`, `tools/gfx_strippng.py`); never delete a probe once it answered a
  question - the next strip needs it again.

## Status
`docs/status.md`: done, next, open bugs. Update it at the end of every session.
