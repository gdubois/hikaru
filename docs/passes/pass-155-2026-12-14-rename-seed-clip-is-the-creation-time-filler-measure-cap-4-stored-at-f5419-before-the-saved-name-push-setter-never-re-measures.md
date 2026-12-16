## Pass 155 (2026-12-14) - RENAME-seed clip is the creation-time filler measure: cap 4 stored at f5419 before the saved-name push; setter never re-measures
Slice owner: SeedClipHunt. Base JP ROM `rom/Hikaru no Go (Japan).gba`; EN build `build/Hikaru no Go (English).gba`
(sha1 0237f5bae3686e768cba4b7e082c987f89f139b7); scratch under `work/gfx/p155/` (save copy
`save8_proof.sav` from `work/qa/p154/`, read-only source). No build, no commit, no status.md edit.
Continues the 8-char name workstream: pass 154 proved SRAM `0x0E0002A0` keeps all 8 bytes on accepted
saves; pass 152 proved the shared row creator `0x08028424` stores cap = the seed's total glyph count at
`row+0x12` (`strh r0,[r4,#0x12]` at `0x0802850A`). This pass locates the RENAME-band clip UPSTREAM of
the creator and falsifies all three proposed clip mechanisms.
## Verdict
The clip is **not a truncating copy and not a lead-byte stop**. No stored buffer ever holds `41 42 43 44`
alone: at seed time the composer buffer `0x0200DFF8` holds the **empty-name filler** (`81 40` x4 + NUL),
the row is **created from that filler** (cap 4), and the saved name is pushed into the same buffer
**16 frames later** without any re-measure. The printer honors the stale cap, so the band shows the
first 4 of the 8 glyphs that are actually in the buffer.
Timeline (watchpoints `tools/shared/tools/ramwp.py`, EN build + `work/qa/p154/r_rename.txt`,
save `work/gfx/p155/save8_proof.sav`; frame window 5300-6100):
- **f5418**: composer buffer `0x0200DFF8` zero-cleared (0x100 bytes), then 0xFF-painted (pad-fn region
  `0x0802503C-0x08025048`).
- **f5419**: pad loop `0x0802532C-0x08025346` (lr `0x080252A3` caller side) writes `81 40` pairs over
  `[obj+0x10]+0x1E0` for `obj+0x11` bytes (composer object `0x0200DE18`; +0x11 = 8 bytes -> 4 pairs),
  then a NUL terminator at `0x08025348-0x08025358`. **After** the pad, the same function creates the
  row: `bl 0x8028424` at **`0x08025386`** with r0 = the padded buffer. Measure `0x08028A64` sees 4
  stride-2 lead-byte glyphs: cap = 4 (`0x0802850A`), width = A*4 = 16; seed `0x0200DFF8` stored
  `row+8` (`0x08028512`); row `0x02010894` stored into `composer+0xC` at `0x0802538A`.
- **f5435**: the composer draw pushes the saved name from the WRAM keypad copy **`0x0200B154`** (which
  already holds `41..48 00` from boot save-load) into `0x0200DFF8` via the strcpy-class `0x060DD4`
  (`0x060D10`, bl `0x08025504`), then the row setter `bl 0x08028B70` at `0x0802551C` re-points
  `row+8` (already DFF8) and ORs bit0 of `+0x1A`. The setter is `str r1,[r0,#8]` + flag OR only -
  **it never re-measures cap**.
- **f6000/f8400 shots**: band = `ABCD` - the 8-glyph string in DFF8 printed cap-bounded to 4 glyphs.
  (The 4-glyph form exists only as printed output; SRAM 0x2A0 and 0x154 both hold the full 8 bytes
  throughout.)
Within-frame order at f5419 (pad before creator) is inferred: only the post-pad state (`81 40` x4 + NUL)
measures to cap 4 / width 16; the cleared or 0xFF-painted states measure 0 or ~hundreds, and the
cap/width registers at the creation-time write confirm 4/16.
## The three proposed mechanisms, all falsified
- Fixed byte/pair count in the copy: falsified - the push copy `0x060D10` copies the whole NUL-terminated
  string (DFF8 holds `41..48 00` from f5435 on); nothing truncates to 4 pairs here.
- `+0xF` slot counter reuse: falsified - that counter is the typed-path insert gate (saturates at 4 with
  the buffer full); the seeded push path does not consult it.
- Validity stop on non-SJIS lead bytes: falsified - measure `0x08028A64` counts half-width bytes
  (stride-1 accumulator B) without rejecting `0x41..0x48`; an 8-half-width seed measures cap 8
  naturally (pass 152).
## Patch assessment (no build this pass)
Allocation invariant (pass 152, re-confirmed here by disasm of the two space calls at the creator):
`0x080287FC` carves a contiguous run of **cap**-sized units from pool A (bitmap at pool+0xc, free count
at +6); `0x080288E8` carves a **width**-sized run from pool B (pool+0x1c, count at +0xa). Filler seed:
cap 4 / width 16. An 8-half-width seed: cap 8 / width 16 - pool B identical, pool A doubles.
- **Unsafe shape - raise cap after creation** (e.g. patch setter `0x08028B70` to re-measure): pool A's
  run was allocated for 4 units; printing 8 half-width glyphs overruns into neighboring runs -
  pass 152's black-screen failure mode. The setter is also shared: 11 bl sites
  (`0x8015016`, `0x8015038`, `0x801510a`, `0x801512c`, `0x8015198`, `0x8015204`, `0x801529c`,
  `0x80152be`, `0x8015426`, `0x801a366`, `0x802551c`). Do not patch.
- **Safe shape - make creation see the real name**: get the saved-name push into `0x0200DFF8`
  *before* the pad/creator at `0x08025386` (reorder the scene-init push ahead of the composer
  clear, or have the pad function seed from `0x0200B154` when a flag is set). Then measure and both
  allocations are consistent by construction (cap 8 -> 8 pool-A units; width 16 -> same as filler).
  Side-effect surface: the pad/clear function and the push copy are shared with the typed path's
  composer (the typed path shows live chars from the same buffer), and the push is script-scheduled
  (f5435 op) vs creation (f5419 init) - a reorder touches the scene-init sequence, not a single
  instruction. Medium risk, the only shape that keeps measure/allocation coherent.
- **Do not patch**: the copy `0x060D10`/`0x060DD4` (shared with the typed-path push; already full-string),
  the creator/measure (every row), the pad filler constants (typed-path clear), the save write-back
  `0x08028DB8` (separate path, pass 154).
## Dead leads
- `ramwp` lr readout during the creator is unreliable: the observed `lr=0x004BBF` at the cap/seed
  writes matches no `bl` to `0x08028424` (the creator's own inner `bl`s clobber lr; `0x08004BBA`'s bl
  targets `0x805f25c`, a bitmap allocator, not the creator). Identification came from register
  signatures instead (r4 = composer object `0x0200DE18`, sl = r1 = `0x0200DFF8`, row stored to
  `composer+0xC`).
- First bit-mask bl xref scan was incomplete (missed `0x080150F4` and others). Capstone-verified scan
  finds 17 `bl 0x8028424` sites; the scene-block sites `0x08014F38/58`, `0x08015004` (pool literal
  `0x0200A6F0`) pass scene-block-relative pointers, not DFF8 - the composer pad function `0x08025386`
  is the name-row creator.
- Hypothesis "a 4-pair truncating copy feeds the seed": falsified - DFF8 holds the full string from
  f5435 on; the 4-glyph band is print-cap clipping of a full buffer.
## Repro
```
wsl -e python3 tools/mgba_run.py "build/Hikaru no Go (English).gba" --route work/qa/p154/r_rename.txt \
  --frames 8500 --sav work/gfx/p155/save8_proof.sav --shot 5400,5500,6000,8400 --shot-out work/gfx/p155/repro
wsl -e python3 tools/shared/tools/ramwp.py "build/Hikaru no Go (English).gba" --route work/qa/p154/r_rename.txt \
  --frames 6100 --from 5300 --addr 0x020108A6 --type write --max 30 --sav work/gfx/p155/save8_proof.sav   # cap write
... --addr 0x0201089C --type write --max 10 ...   # seed-pointer write (creator stores DFF8 at f5419)
... --addr 0x0200DFF8:8 --type write --max 60 ... # full DFF8 write sequence (clear/FF-paint/pad/push)
```
Artifacts: shots `work/gfx/p155/repro/Hikaru_no_Go__English__gba_f00{5400,5500,6000,8400}.png`
(6000/8400 = ABCD band, vision-verified), dumps `work/gfx/p155/{iwram,wram}{5445,6000}.bin`,
save copy `work/gfx/p155/save8_proof.sav`.
## Open
- Pool A capacity/fragmentation for an 8-unit contiguous run (unmeasured) - the safe-shape patch needs
  a live proof run before ship.
- Whether the scene-init reorder lives at the script op level or needs a function-level hook into the
  pad/clear fn (not reverse-engineered here).
