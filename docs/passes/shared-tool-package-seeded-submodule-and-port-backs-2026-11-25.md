## Shared tool package seeded - submodule and port-backs (2026-11-25)

Game 1's share of the pass that made the tool split real (game 2's entry:
`docs/passes/pass-02-shared-tool-package-seeded-seam-measured-2026-11-25.md`; ruling:
`docs/decisions.md` 31, superseding 30's "extract after game 2's Phase 1").

- `tools/coupling.py` (written this session to measure the seam) now lives in the shared package and this
  repo's duplicate is deleted: `python3 -X utf8 tools/shared/tools/coupling.py` re-measures, `--tsv DIR`
  writes the inventory. Numbers unchanged: **87 of 128** `tools/*.py` bake a game-1 address or name a
  game-1 ROM, **41** generic candidates, 13 of 34 tests assert shipped addresses, **84 of 163** files juggle
  `sys.path`.
- Submodule `tools/shared` -> `github.com/gdubois/gba-re-tools` (private), plus `!tools/shared/` in
  `.gitignore`: without that line the `tools/*/` rule hides the submodule, which is the trap AGENTS.md
  already records for `tools/lua/`. Nothing is imported from the package yet - this tree keeps running its
  own `tools/` copy until the extraction pass moves each caller, so the move is one commit per caller rather
  than a half-migration.
- **Port-back of a harness bug that cost game 1's pass-48 handicap-pad sheet**: the mGBA shim's
  `memory.<region>.u8[0:]` stops one byte short of `region.size`, so `--dump palette:0:1024` wrote 1023 bytes
  and every consumer that reads the buffer as u16 pairs (`gfx_blocksheet.py --pal`, `blobs.py`) shifted every
  colour - the sheet still proved shape and blanking, only its hues were meaningless. `region_bytes` now slices
  `u8[0:region.size]`; proven on the JP dump at f700 of `boot.txt` (dump is 1024 bytes). The pass-48 entry in
  `docs/skill-gotchas.md` blamed the game ("Hikaru's dumps are 1023 bytes") and told callers to pad - the shim
  was the culprit, and that advice is now wrong.
- Docs wired: AGENTS.md Paths bullet (submodule, contract, seam numbers), `tools/README.md` seam paragraph
  points at the submodule, status `Resume here` bullet 3 amended.

Owed by the extraction pass, in order: land the `mgba_run.py` fix in the shared copy; move the 41 generic
tools with their callers; the game-shaped ones (`hg03.py`, `hg04*`, `rankprobe.py`) get their tables passed
in; the repo-gate ones (`check.py`, `textindex.py`, `splitstatus.py`) stay put; `smoke.py`'s
first-flag-is-the-ROM-path bug is still owed here.
