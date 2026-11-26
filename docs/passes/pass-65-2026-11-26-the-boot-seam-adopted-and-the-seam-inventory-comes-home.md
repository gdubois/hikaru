## Pass 65 (2026-11-26): the boot seam adopted, and the seam inventory comes home

Tooling pass, no ROM change: the submodule moves from `66bacaa` to `f52e7a0` (gba-re-tools, pushed),
the 11 mGBA runners stop pasting their own boot preamble and call the package's seam instead, and
this repo takes over its own seam inventory (`docs/re/seam.tsv` + `docs/re/tool-seam.md`) from the
package. Game 2 did the same moves as its passes 43 and 46; this is game 1 catching up.

**Boot clean-cut (11 tools: `hg03_trace mgba_run mgba_snap pcbreak rambp ramwatch ramwp rankprobe
vram_trace vram_watch vramtilewatch`).** Each one used to hand-paste the boot: a `BUILD` variable, a
`glob` over `tools/mgba-build/python/lib.*` onto `sys.path`, `import mgba_env  # noqa: F401` for its
import-time side effect, and the same eReader comment re-typed 11 times. All of that collapses to the
package's function, called out loud:

```
sys.path.insert(0, os.path.join(TOOLS, "shared", "tools"))
from mgba_env import ensure_env  # noqa: E402
ensure_env()
```

The package still runs the boot at import time (`d64556a`), so the shape is safe and an external
`LD_PRELOAD=…` invocation (`AGENTS.md` probe lines, `qa_shots`' subprocess rows, route headers) still
never re-execs - the marker is exactly that `LD_PRELOAD` contains `mgba-shim.so`.

**Poke folding (3 of the 11 had their own copies).** `parse_pokes` (the one `FRAME:ADDR:VAL[:WIDTH]`
grammar) and `poke` (the EWRAM/IWRAM writer) now come from `mgba_env`: `mgba_run` loses its 3-field
parse and its `ram_region` byte loop, `ramwp` loses `parse_poke`, `vramtilewatch` loses both its parse
and its `poke`. Two behaviour notes, kept rather than smoothed over:

- `vramtilewatch`'s own `poke` masked the offset (`& 0x1FFFF` / `& 0xFFFF`), so an EWRAM write at or
  above `0x02020000` wrapped into low RAM - no error, wrong byte. The seam fixes it; the trap is now in
  `docs/skill-gotchas.md`. Its own `--poke-each` help already promised IWRAM/EWRAM only.
- `ramwp` keeps **its own** `poke`, and deliberately: its `SEG` list reaches the VRAM and SRAM windows,
  and `docs/re/graphics.md` §Rank-up banner's negative result was taken with
  `--poke-each 30000:0x0E000281:1:1` - an SRAM write the shared writer refuses by design. It takes the
  shared grammar, not the shared writer (`mgba_run --poke` used to silently skip an out-of-RAM address;
  the seam raises, and no documented call here pokes outside RAM).

**Seam locality.** `python3 -X utf8 tools/shared/tools/coupling.py --tsv > docs/re/seam.tsv` from the
repo root: rows byte-identical to the package's `seam-hikaru.tsv` (sha256 `b28be64e…2a689f55`), so the
conversion re-classed nothing. Counts unchanged: **104 tools / 17 generic / 87 game-bound; 32 tests, 13
asserting shipped addresses; 86 of 136 files juggle `sys.path`.** `docs/re/tool-seam.md` carries the
meter, the grammar, those counts and the 17 stay verdicts (5 gate tools, `rankprobe.py` as a worked
example per ruling 10, 8 tools bound to this repo's `mgba_run`, `atlasmap.py`→`mesen_qa.py`,
`gfx_labelbands.py`→`gbagfx/gfx_labels`, and `gfx_labelpaint.py`'s name-entry `FACES` table).

**Package side (pushed: `03f8bd7` then `f52e7a0`).** `seam-hikaru.tsv` deleted here now that game 1
owns its copy; the README's consumer pointer row stops saying "pending game-1 session", its boot-seam
row describes the explicit `ensure_env()` shape, and `coupling.py`'s docstring stops naming the TSV.
Found on the way and fixed upstream (`f52e7a0`): the package's own `tools/tests/test_mgba_env.py`
restored `LD_PRELOAD` to the **empty string** after its module-level import. Both game repos guard
their emulator-backed tests on `"LD_PRELOAD" in os.environ`, so the leftover empty marker un-skipped
them in a process that never preloaded the shim, and the cold boot took the whole pytest session down
(three tests printed, then exit 1). At the old pin that test file did not exist, which is why this
repo's gate was green before. Restoring the real value or deleting the key, plus a test that the
marker is never left as "".

**Docs:** `AGENTS.md`'s tool-layer ruling now points at this repo's seam files (26 package tools, not
25); `docs/coding-standards.md`'s mGBA-import bullet is the explicit `ensure_env()` shape;
`tools/README.md`'s harness header names the seam; one trap added to `docs/skill-gotchas.md`.

**Gates run.** `python3 -X utf8 build.py` -> `build/Hikaru no Go (English).gba` sha1
`8d66e2152b16332b9580381c2c2d1b774aed32d6` (crc32 `8EC93109`, free `0x7fc78b`) - **identical to the
verified build in `docs/status.md`**: this pass touches probes, not stages. Suite, both ways it can be
invoked: plain `python3 -X utf8 -m pytest -q` -> 149 passed, 5 skipped (the emulator tests skip
themselves without the shim marker, as at the old pin: `118 passed, 5 skipped` before this pass);
with `LD_PRELOAD=$PWD/tools/mgba-build/mgba-shim.so` so the emulator-backed tests really run against
the converted runners -> 155 passed, 1 skipped. Package suite: 41 passed. Cheap probes re-run off the
converted runners against the JP base, no `LD_PRELOAD` in the environment so each went through the
seam's re-exec: `mgba_run --poke 100:0x0200CFC8:1` rc=0, `ramwp --poke 200:0x0200CFC8:7
--poke-each 150:0x0E000281:1:1` rc=0 (printed `poke 0200CFC8 = 00000007 at f=200`, 200 write hits - the
SRAM write still lands, which is the divergence kept), `vramtilewatch --poke-each 200:0x0202A9A8:1:1`
rc=0, and `--help` on all 11 converted tools rc=0 (the module-level `import mgba` proves the shim
preloaded).
