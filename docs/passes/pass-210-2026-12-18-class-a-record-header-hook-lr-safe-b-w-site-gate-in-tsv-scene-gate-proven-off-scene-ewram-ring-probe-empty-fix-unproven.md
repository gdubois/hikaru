## Pass 210 (2026-12-18) - Class A record-header hook - lr-safe B.W site gate in TSV - scene gate proven off-scene - EWRAM ring probe empty - fix UNPROVEN

Slice: Class A record-header overlap (open-bugs.md OPEN): record screen Name/Rank header
words overlap on EN and the Name row renders 2 glyphs (per-frame cap computed by the
shared builder blob, the +0x12 force masked every frame). Clean fix class per the ledger:
engine-side runtime redraw of the header cells from the WRAM row buffer; first attempt
hooks the row builder's epilogue at site `0x08025478` (`ldr r0,[r4,#4]; adds r0,#1`)
-> cave `0x0809FF20`, re-appending the saved name after seg1's NUL and forcing the
row-0 glyph cap to 7 (`tools/build_record_hdr_hook.py`, `patches/record_hdr_hook.tsv`).

### What landed in the tree (tests green, NOT committed - coordinator gate)

1. **lr clobber found and fixed.** The first cave variant entered with a THUMB `bl` at
   the site. At the site `lr` holds the CALLER's return address (the builder returns via
   `pop {r1}; bx r1`, never through lr, but its caller ends in `bx lr`), so the BL sent
   the caller into the middle of this epilogue: measured on `tools/routes/crt_record.txt`
   scratch - Konami logo by f5000 (three variants - miss/nogate/varA - all reset, the
   reset masked which defect was which). Gate and cave return are now 4-byte `B.W`
   branches (register-free). `tools/build_record_hdr_hook.py` pins this with capstone
   decode asserts (gate mnemonic != bl; cave tail `b`/`b.w` to `0x0802547C`);
   `tests/test_record_hdr_hook.py` pins the same contract plus the pool words, the cap
   store `strb r1,[r0,#0x12]` with `movs r1,#7`, the idempotence `cmp r0,#0x20`, and the
   scene-gate compare. 21 tests green (record_hdr_hook + cave_map + stage_shape + stages).
2. **build_cave pass 2 rewritten.** Keystone widens some ops to 32-bit forms (adds.w,
   ldr.w), so source lines are not 1:1 with halfwords; the literal-pool patcher now walks
   decoded instructions instead of source lines. Shipping TSV byte-identical across the
   refactor (diff-verified).
3. **`--debug` probe flag** (pass-208 pattern): emits `work/qa/record_hdr_debug.tsv` -
   same site gate, cave stores one 11-word tuple per builder call into an EWRAM ring at
   `0x02030000` (idx word + 512 x 44-byte tuples: frame ptr, [r4+0..0x1C], desc ptr
   `[r4+0x12]`, cap `[desc+0x12]`), never wired into build.py.

### Dead ends / open blockers (this is the live work)

- **The shipped scene gate is off-scene.** Gate word `0x082CF1DC` was taken as "record
  row-0 script ROM pointer" via `DE18 = 0x0200DE18`. Pass-155 pins `0x0200DE18` as the
  NAME-ENTRY COMPOSER object (and `0x0200DFF8` as its row buffer): the gate therefore
  hits on the NAME-PAD scene, not the record panel. Measured: with the gate live,
  `crt_record` f6000 shows the pad one keystroke behind the ungated run (md5 diverge
  f6000-f8000, f9500 = pad instead of panel) - the hook corrupts name entry and never
  touches the record panel. The gate needs a record-side field; the ring probe below was
  meant to supply it.
- **EWRAM ring probe came back EMPTY.** `work/gfx/p209/dbg.gba` (base + debug TSV via
  `tools/banner_colour_apply.py`) ran `crt_record` 9600 frames; `--ramdump 5000/9500:wram`
  show `0x02030000` all zeros (idx = 0) at both frames, i.e. the debug cave's stores never
  landed - either the cave never executed or the dump window/region does not cover
  `0x02030000`. Unresolved at budget stop; next probe: verify the dump covers the address
  (poke a sentinel at f100, re-dump), then re-run. If the region is fine, the cave is not
  executing at all and the site/entry assumption for the debug variant needs re-checking.
- Shot evidence kept: `work/gfx/p209/{shots_fix,div_fix,div_nogate,dbgshots}/`,
  `wram5000.bin`, `wram9500.bin`, `cmp_HikarunoGo{Japan,English}/`, `cmp_scratch/`.
  JP-base comparison shots for the record panel exist from the pre-hook runs
  (`cmp_HikarunoGoJapan/..._f008000/f009500`).

### State at hand-off

`patches/record_hdr_hook.tsv` in tree carries the lr-safe B.W gate + cave but its scene
gate is WRONG (hits name pad); do NOT commit it as-is - the gate word must be re-derived
from the ring probe (or an alternative record-side identifier) before the commit-point ping
to Main. Tests pin the current (wrong-gate) contract; the gate-word pin moves with the fix.
No build/, no BPS, no commit from this slice.
## Bisect addendum (2026-12-18, coordinator follow-up: ring-probe dead end)

- **Dump window cleared.** The `--ramdump N:wram` files are 262144 B = the full 256 KB
  EWRAM, so `0x02030000` IS covered; the all-zero ring was a real measurement, not a
  window miss.
- **Patch application cleared byte-by-byte.** JP-poke ROM (`dbg.gba`) and EN-chain
  scratch (`scratch_en.gba`, debug cave as the hook stage) both carry the 4-byte B.W
  gate at `0x08025478` and the cave bytes at the cave address; the stage apply asserts
  the old bytes matched before writing.
- **Sentinels added to the debug cave** (S0 = 0x5A store before any frame read at
  `0x0203F000`, S1 = 0xA5 after, at `0x0203F004`) so "cave never ran" is separable
  from "cave faulted in the frame reads". Found and fixed a pool-order bug en route:
  literal-pool placeholders bind in code-appearance order, so the first sentinel ldr
  was getting the RING base and faulting on the next `ldr [512]`; `DBG_POOL` now
  `[S0, RING, COUNT, S1]` and tests/test_record_hdr_debug_cave.py pins the 4-word pool.
- **Cave moved 0x0809FF20 -> 0x0809FF30** (builder + test + `docs/re/caves.tsv` row).
  The overlap theory against `caret_cave_9ff00` is DEAD: that cave is 20 bytes
  (0x9FF00-0x9FF13); the earlier "span end 0x9FF29" was a print bug - the TSV off
  column is DECIMAL and was re-parsed as hex. The move is harmless (zero run to
  0x080A0028 in base) but was not caused by a collision.
- **Sentinels still zero => the site never executed on the probe runs.** JP base +
  `crt_record` 9600: f9500 is the TITLE screen (the route never reaches a text scene
  on the bare JP chain). EN-chain scratch + `crt_record`: f8000/f9200/f10000/f10800
  are a black freeze (route stalls mid-fade on this chain). S0/S1 = 0 at JP
  f1000/f9500 and EN f5000/f8000/f10000. So the empty ring is a ROUTE-REACHABILITY
  artifact on these probe chains, not yet evidence about the cave: no builder call
  ever happened to observe.
- Dead ends recorded: JP-base probe chain invalid (route never advances past title);
  EN `crt_record` black-fade stall; decimal-vs-hex span print bug above.

## Bisect addendum 2 (2026-12-18, second follow-up: execution probes, stop-rule report)

- **Ring/sentinel addresses are game-quiet.** Control EN scratch (hook stage inert on
  these routes) ramdumped at f5000/f9900 and liveness-scanned over
  0x0202F000-0x02040000: exactly one live 16 B block (0x02030BA0, the game own).
  The ring (0x02030000) and sentinels (0x0203F000/4) are not game scratch, so the
  zeros are real measurements, not clobbering.
- **The literal-pool misalignment theory is dead**: build_cave patches ldr-literal
  deltas with aligned-PC semantics (`delta = pool - ((addr+4)&~3)`, asserted %4==0),
  which is exactly the GBA hardware rule; an ldr at an odd halfword offset is legal.
- **Record panel is unreachable on the current chain, hook or no hook.** Control
  `ctrl_en.gba` (shipping TSV, gate inert on these routes) `record_details_click`
  f9900 = black; `crt_record` f9700-f10800 black on every chain including control.
  The name pad IS reached on EN `crt_record` at f5000-f6000 (`div_fix` f6000 shot:
  keypad + AC typed), so the route passes through name entry and dies after. Route
  tuning for these screens was already queued in open-bugs.
- **Halt-cave execution test** (`ctrl_en.gba` site re-pointed to a self-branch at
  0x0809FF30): f3000 = title, f6000 = black. Not separable from route failure
  without same-frame control shots; the run was not repeated at budget stop.
- **Conclusion per coordinator stop-rule**: the cave never executes on any probe
  chain reachable today, and the record scene is not reachable by the routed tours
  on the current chain, so the ring probe cannot supply the gate field. Gate
  re-derivation is BLOCKED on (a) a route that reaches the record panel (queued
  route tuning) or (b) a different execution proof. Do not guess a second gate.
- Tree state at stop: `patches/record_hdr_hook.tsv` = shipping content (lr-safe
  B.W gate+return, cave 0x0809FF30, WRONG scene gate) - still NOT commit-ready.
