## Shared tool extraction landed (2026-11-25)

Ruling 31's extraction pass, run from `../hikaru2` and mirrored here: the game-agnostic half of `tools/`
now lives in the submodule `tools/shared`, one copy serving both games, called as
`tools/shared/tools/<name>.py ROM ...`.

**Moved (24, the ones this repo had):** `atlas_codec atlasgrid band blobs blockcopy boardcells box bps clean
dotfind gfx_font gfx_inklines gfxpatch glyphhunt grid hg03 hg03_sheet mgba_env ramdiff romdiff routetl
ss_png2raw sweep2tsv tilefind`; `vramsum.py` came from game 2 and is now available here too. All 24 were
byte-identical to game 2's copies (`cmp` over every one), so nothing had to be reconciled; their docstring
usage lines now name the shared path. Two needed a real fix rather than a copy: `mgba_env.py` resolves the
vendored `mgba-shim.so` from the *calling* repo's `tools/mgba-build` (a `__file__`-relative lookup would have
looked inside the submodule and silently skipped the preload) and `clean.py` takes the project from the cwd.

**Stayed (the 17 generic-classed rows the filter does not clear):** the gate tools `check.py`, `check_rom.py`,
`textindex.py`, `splitstatus.py`, `skill.py`; `rankprobe.py` (this game's rank-banner shape, ruling 10 - method
for game 2, not shared tooling); and the tools whose helper is repo-bound - `atlasmap.py` drives `mesen_qa.py`
(bakes the built ROM name), `gfx_labelbands.py` imports `gbagfx.py` + `gfx_labels.py`, `gfx_labelpaint.py`
bakes the button FACES table, and `layers / mgba_shots / patchdiff / poke / ppu_regs / ramgrab / regscan /
ss_disp` import this repo's `mgba_run.Session`. `tools/shared/README.md` carries the same list; the gate tools
and `rankprobe.py` also say it in their docstring, and for the helper-bound ones the binding is visible in the
line that imports `mgba_run` / `mesen_qa` / `gbagfx`.

**Callers updated:** 37 files gained `sys.path.insert(0, os.path.join(TOOLS, "shared", "tools"))` or the
four `tools/routes/*.txt` comments, `AGENTS.md`, `tools/README.md`, `docs/coding-standards.md`,
`docs/skill-gotchas.md` and the lettering tools' own docstrings name the new paths; `pytest.ini` now collects
`tools/shared/tools/tests`. `tests/test_gfx_font.py` and `tests/test_ss_png2raw.py` moved with their tool;
`tests/test_gfxpatch.py` stayed (it gates this repo's `patches/gfx_*.tsv` and the `build.py` stage wiring), as
did every `test-offset` row, now importing from the shared dir.

**The `region_bytes` fix** (`u8[0:region.size]`) was already in this repo's `tools/mgba_run.py` (landed with the
submodule pass, proven 1024 bytes at f700 of `boot.txt`), so nothing was ported; `mgba_run.py` is offset-class
and stays repo-side, so the README's "Known bugs" note now records it as fixed in both game repos rather than
promised to a shared copy.

**Measured after the cut** (`python3 -X utf8 tools/shared/tools/coupling.py`): 104 tools, 17 generic, 32 tests
of which 13 assert shipped addresses, 86 of 136 files juggle `sys.path`. Inventories regenerated:
`tools/shared/seam-hikaru.tsv`. `python3 -X utf8 tools/check.py` after the cut: **118 passed, 5 skipped** -
identical to the pre-cut suite.
