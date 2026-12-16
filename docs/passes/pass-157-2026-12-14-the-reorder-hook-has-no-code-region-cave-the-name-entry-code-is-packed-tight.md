## Pass 157 (2026-12-14) - The reorder hook has no code-region cave - the name-entry code is packed tight
Slice owner: ReorderProbe. Base JP ROM `rom/Hikaru no Go (Japan).gba`; EN build
`build/Hikaru no Go (English).gba` (sha1 0237f5bae3686e768cba4b7e082c987f89f139b7); scratch under
`work/gfx/p157/`. No build, no commit, no status.md edit. Continues the 8-char name workstream: pass
155 pinned the RENAME-seed clip (creation-time filler measure; cap 4 stored at row+0x12 at f5419
before the saved-name push at f5435; the row setter 0x08028B70 never re-measures) and left two opens -
pool-A 8-unit capacity and the reorder hook level. This pass maps the injection-cave landscape for the
reorder patch and measures the code region as packed.
## Verdict
The reorder shape - make creation see the real name by pushing the saved name into `0x0200DFF8` before
the pad/creator `bl 0x08028424` at `0x08025386` - is still the right shape, but hosting it needs an
injection cave, and the game's code region has NO slack. Measured: the code region
`0x08000000-0x08068F00` (which contains the hook at `0x08025386`) has ZERO zero-runs >= 40 bytes. Every
candidate cave is in a data / tilemap / graphics section (overwriting risks rendered tiles) or the far
tail (ambiguous refs, at/past bl reach). The patch is BLOCKED on injection space, not on the shape.
NOT implemented this pass; pool-A capacity also not measured.
## ROM layout (measured)
- File 16 MiB (`0x1000000`), ends `0x09000000`.
- Used region ends with the EN translation text at `0x08812F36` ("...Aki...ra Touya?", "...Kimihiro
  Tsutsui..."); the tail `0x08812F39-0x09000000` (8.3 MiB) is post-text zero padding.
- The name-entry scene code (hook `0x08025386`) sits in the code region `0x08000000-0x08068F00`.
## Cave landscape (measured)
- Code region `0x08000000-0x08068F00`: 0 zero-runs >= 40 bytes. Packed - no in-code cave near the hook.
- Close zero runs (`0x08068FA3` 50B, `0x080725B7`, `0x0809AC7B`, `0x0809FE81`, `0x080FE800`): each
  bordered by `0x00-0x33` tilemap/graphics data or pointer tables; overwriting risks rendered tiles.
- Tail `0x08812F39` (8.3 MiB): 2898 candidate 4-byte refs from the used region, but samples land
  outside the ROM (`0x8cb431c` etc.) - mostly false positives; still ~8.3 MiB from the hook, at/past
  practical Thumb-BL reach. Not usable.
- FF clusters (`0x084F7384` 136B, `0x08500361` 163B): data-section edges, ~4.8-5.0 MiB from the hook,
  near the bl-range edge; unused-ness unconfirmed. Not adopted.
## Hook level (partial RE)
The f5435 push is a FUNCTION CALL in scene-init code (strcpy-class `0x060DD4`/`0x060D10` from the WRAM
keypad copy `0x0200B154` via `bl 0x08025504`), 16 frames after the pad/creator at f5419 - not a ROM
script op. So the reorder is a code-level hook into the pad fn, not a data swap of script ops.
## Open
- Pool-A contiguous 8-unit run at f5419/f5435 (NOT measured this pass).
- The patch: needs a safe injection cave. Next step - a full pointer-reference scan of the FF clusters
  (or a bl-range-confirmed cave) before implementing.
## Repro
```
wsl -e python3 work/gfx/p157/inspect3.py   # code-region zero-run scan + FF cluster dumps
wsl -e python3 work/gfx/p157/tailcheck.py  # ROM size, tail context, tail pointer scan
```
