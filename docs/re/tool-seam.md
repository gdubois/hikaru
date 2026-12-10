# The tool seam: this repo measured against the shared package

The shared package (`github.com/gdubois/gba-re-tools`, submodule `tools/shared`) holds the
game-agnostic tools and its README carries the split rules plus the per-tool index. **This file is
the other half: this repo's seam inventory and the per-tool stay verdicts.** It moved out of the
package README (2026-11-26) - the repo that can re-measure the rows owns them.

- Meter: `python3 -X utf8 tools/shared/tools/coupling.py`, run **from this repo's root** (it globs
  this cwd's `tools/*.py` + `tests/*.py`) - counts plus the generic candidate list.
- Class grammar: tools `generic | offset | offset,rom-name | rom-name`, tests
  `test-generic | test-offset` - defined in `tools/shared/tools/coupling.py`'s docstring.
- Inventory: `docs/re/seam.tsv` = the `--tsv` rows. Regenerate it after every tool move and check a
  moved tool against the row, not against memory:

  ```
  python3 -X utf8 tools/shared/tools/coupling.py --tsv > docs/re/seam.tsv
  ```

  (from this repo's root; the boot-seam pass of 2026-11-26 proved its own churn pure - the rows
  regenerated here are byte-identical to the package's last `seam-hikaru.tsv`, sha256
  `b28be64e…2a689f55`, so nothing moved and no row re-classed.)
- Current counts (2026-12-10, re-measured after the shared-module move of gfx_unstage, tsvverify,
  sspal and gfx_strippng): **141 tools / 31 generic-classed / 110 game-bound; 53 tests, 21 of them
  asserting shipped addresses (those stay with the game); 116 of 194 files juggle `sys.path` to
  reach `tools/`.** The four movers survive here as ten-line shims (the `gbagfx.py` pattern), so
  their rows still count in this repo's inventory.

**`generic` is a filter, not a verdict - here is the verdict (refreshed pass 78, moved-tools addendum
2026-12-10).** Moved: the tools in the `tools/shared/README.md` index (`hg03.py`, `hg03_sheet.py`,
`plate_core.py` included; `mgba_env.py` seeded at extraction and grown into the boot seam; `ss_warp.py`,
`ss_save.py`, `ss_disp.py` and `ss_obj.py` joined in pass 78, which deleted this repo's byte-identical
`mgba_state.py`, `ss_disp.py` and `ss_obj.py` - game 2's pass 91 deleted its copies, and its worker
proved the package CLIs write byte-identical states, dumps and objmap rows). **2026-12-10: `gfx_unstage`,
`tsvverify`, `sspal` and `gfx_strippng` joined the package** (their logic tests moved with them or were
written there: `tools/tests/test_gfx_unstage.py`, `test_tsvverify.py`, `test_sspal.py`; `gfx_strippng`
took `--painter` as a required argument so no repo painter name is baked into the package). This repo
keeps ten-line shims for all four: `tsvverify`'s pins this repo's base ROM via `TSVVERIFY_BASE`,
`gfx_strippng`'s supplies the painter search path and default; every documented call site keeps working.

The generic-classed rows that stay in this repo, each saying so in its own docstring or here: the
gate tools `check.py check_rom.py textindex.py splitstatus.py skill.py` (one pinned `rom.sha1`, one
`text-index.tsv`, one pass log, one vendored skill folder); the shims `gbagfx.py ramwp.py tbl.py`
(plus the four 2026-12-10 movers above) - the implementation already lives in the package, these
ten-line files only keep `tools/<name>.py` call sites and `import <name>` working;
`rankprobe.py` (this game's rank-banner star band and its ~f11300 panel frame are its worked example -
a method for game 2, not shared tooling, ruling 10); `compliance.py` (imports this repo's `slots`);
`kana_sheet.py` (montages a kana_ink template map for the eye pass - generic, but this repo's hunt is
its only caller; it moves if game 2 asks for it); the tools whose helper is repo-bound, the binding
visible in the line that imports it - `gfx_labelbands.py` imports `gbagfx.py`/`gfx_labels.py`,
`gfx_bandtext.py` imports `gfx_labelbands.line_mask` (and `inkcheck.py`/`gfx_cellmap.py` import the
same pair, so they stay too), and `layers mgba_shots patchdiff poke ppu_regs ramgrab regscan` import
this repo's `mgba_run` (`Session`, `plan_of` - `mgba_run.py` is offset-class: routes, screen boxes,
the `Session` those tools import, so it stays repo-side and this repo carries its fixes); plus
`gfx_labelpaint.py`, whose baked knowledge is this repo's name-entry button `FACES` geometry rather
than an address (game 2's pass 41 quarantined its own copy of that machinery as dead - this repo's is
the live one). Nothing was parameterized to move any of them: a tool that needs a repo helper stays
with the helper. Two rows left the generic set with this refresh: `atlasmap.py` names a ROM, and
`ss_disp.py` is in the package now.

## The boot seam and the poke grammar (`tools/shared/tools/mgba_env.py`)

11 runners boot mGBA and 3 of them write RAM; all of it is the package's now
(`hg03_trace mgba_run mgba_snap pcbreak rambp ramwatch ramwp rankprobe vram_trace vram_watch
vramtilewatch`):

```
sys.path.insert(0, os.path.join(TOOLS, "shared", "tools"))
from mgba_env import ensure_env  # noqa: E402
ensure_env()                     # vendored mgba-build on sys.path + the LD_PRELOAD re-exec
```

The per-tool copies of that preamble (`glob` over `tools/mgba-build/python/lib.*`, the `BUILD`
variable, the re-pasted eReader comment) are gone. The package's boot still also runs at import time,
so the shape is safe either way, and an external `LD_PRELOAD=…` invocation (`AGENTS.md` probe lines,
`qa_shots`' subprocess rows, route headers) never re-execs - the marker is exactly that
`LD_PRELOAD` contains `mgba-shim.so`.

Poke grammar: `parse_pokes` (`FRAME:ADDR:VAL[:WIDTH]`, base-0, WIDTH default 4) and `poke`
(the little-endian EWRAM/IWRAM writer) are the package's, replacing the copies in `mgba_run`
(3-field parse + the `ram_region` byte loop), `ramwp` (`parse_poke`) and `vramtilewatch`
(its own parse + a `poke` that masked offsets with `& 0x1FFFF`/`& 0xFFFF`, so an EWRAM write at or
above `0x02020000` - e.g. `0x0202A9A8` - landed at the wrong byte; the seam fixes it).

Two deliberate divergences, kept rather than unified:

- `mgba_run --poke` used to **silently skip** an address outside EWRAM/IWRAM; the seam raises. No
  documented call in this repo pokes outside RAM (the probes that need SRAM use `--sav`, or `ramwp`).
- `ramwp` keeps its **own** `poke`: its `SEG` list also covers the VRAM and SRAM windows, and
  `docs/re/graphics.md` §Rank-up banner proves the difference matters here - the negative result that
  closed the banner question was taken with `--poke-each 30000:0x0E000281:1:1`, an SRAM write. Its
  `--dump` still uses the same `SEG` list. So `ramwp` takes the shared grammar but not the shared
  writer; `mgba_env.poke` is EWRAM/IWRAM only.
