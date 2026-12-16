## Pass 159 (2026-12-14) - The reorder has no confirmed-safe host: FF caves are build artifacts, close caves need a runtime proof, in-place is blocked by the shared pad-base literal, pool-A fits but is not binding
Slice owner: ReorderHostHunt. Base JP ROM `rom/Hikaru no Go (Japan).gba`; EN build
`build/Hikaru no Go (English).gba` (sha1 0237f5bae3686e768cba4b7e082c987f89f139b7); scratch under
`work/gfx/p159/`. No build, no commit, no status.md edit. Continues the 8-char name workstream: pass
155 pinned the RENAME-seed clip (creation-time filler measure, cap 4 stored at `row+0x12` at f5419
before the saved-name push at f5435), pass 157 mapped the injection-cave landscape (code region
`0x08000000-0x08068F00` packed tight, zero zero-runs >= 40B). This pass settles the two pass-157
opens - cave confirmation and the in-place host shapes - and measures pool-A capacity.
## Verdict
The reorder - make creation see the real name by pushing the saved name into `0x0200DFF8` before the
pad/creator `bl 0x08028424` at `0x08025386` - is still the right shape, but it has **no confirmed-safe
host**. (1) No cave is confirmed safe: the two FF clusters are build artifacts (structured data in the
JP base), and the five close zero-runs are unreferenced but bordered by graphics data a pointer scan
cannot rule out as rendered. (2) All three in-place shapes are blocked: the pad/creator and the push are
separate functions with a row data-dependency (2a), the creator's seed base shares one pad-base literal
with the filler write (2b), and the setter runs long after both allocations (2c). (3) Pool-A is NOT the
binding constraint: 8 contiguous glyph units are free at f5419 and an 8-unit alloc fits exactly. The
cheapest path forward is a close-run cave (CR-2) gated on a scratch-ROM render proof; absent that proof
the reorder ships as-is (4-char seed clip).
## 1. Cave confirmation (step 1)
Full little-endian 4-byte reference scan of the used region (`0x0-0x08812F39`) against the two FF
clusters and five close zero-runs (`p4_caveref.py` -> `p4_out_jp.txt` / `p4_out_en.txt`), plus border
characterization (`p13_cavewide.py` -> `p13_out.txt`).

**Result: 0 LE u32 references to ANY of the 7 candidates** in both the JP ROM (`0x0-0x800000`) and the
EN build (`0x0-0x1000000`).

**FF clusters - NOT viable.** The "FF clusters" are clean 136B / 163B FF runs ONLY in the EN build. In
the JP base the same offsets hold structured, non-FF data:
- `0x084F7384`: `9f 71 ff ff ff e7 ... 13 11 91 ff af 97 fe ...` (FF-run = 0 in JP).
- `0x08500361`: `50 66 86 99 99 cb f9 ...` (FF-run = 3 in JP, not a clean run).

The clean FF is a `build.py` re-pack artifact of the 8MB -> 16MB expansion, not original free space.
Patching the JP base at these addresses corrupts used data. **Verdict: no.**

**Close zero-runs - CONDITIONAL, not confirmable-safe statically.** Byte-identical JP == EN (stable),
0 LE u32 refs to any run page. But the scan counts pointers EQUAL to an address in the run; it cannot
catch (a) tile-INDEX references (tiles are referenced by index inside tilemaps, not by absolute
pointer) or (b) a tilemap BASE pointer that starts BEFORE the run and spans into it. Borders:
- CR-1 `0x08068FA3` (50B): borders are 16bpp tilemap-like (`10 01 00 00 31 13 00 00 ...` = entries
  0x0110 / 0x1331) - most likely a blank gap inside an active tilemap. **Riskiest.**
- CR-2 `0x080725B7` (1989B), CR-3 `0x0809AC7B` (4883B), CR-4 `0x0809FE81` (7943B), CR-5 `0x080FE800`
  (5510B): borders are 4bpp-tile-like (nibbles 0-3), i.e. adjacent to tile data; the runs themselves
  are large all-zero. Could be unused tile space OR active blank tiles - indistinguishable statically.

**Verdict: no confirmed-safe close run.** They are the least-bad conditional candidates; adoption
requires a scratch-ROM proof that overwriting them corrupts no rendered screen.

**Reach note (re-checking pass 157's distance argument):** bl reach from the hook (`0x08025386`) to
every close-run candidate is ~0.9MB at most, far inside the +/-32MB Thumb-bl window, so a plain `bl`
trampoline reaches code directly; the in-cave literal pool / `movw`+`bx` absolute-reach fallback is NOT
needed for these candidates (it would only be required beyond bl range). Distance is not a blocker here.
## 2. In-place host shapes (step 2)
### 2a. scene-init state-machine reorder - BLOCKED
The f5419 handler and the f5435 handler are **not adjacent states of one machine**. The pad/creator
function ends at `0x0802548E` (epilogue `pop {r1}` / `bx r1`); the push handler is a separate function
starting `0x08025494`.
A bl-target scan (`p20_callers.py`) shows the push handler has exactly **one** caller, at `0x08021680`,
inside the record-dispatch function at `0x08021648`; that function tests `cmp r0, #8` at `0x0802166C`
(the type-8 record gate) before calling it. The creator (`0x08028424`) has 13 callers across distinct
regions. So the push is driven by the record-dispatch (type-8 records) and the pad/creator by a
different path - there is no shared jump-table to swap.

Worse, the push cannot run before creation even logically: it is invoked 16 frames AFTER creation
(f5435 vs f5419), and its setter call at `0x0802551C` passes a row pointer read from its argument
structure (`ldr r0,[r7,#0xC]`) - the row that creation produces (the pad stores the creator's return at
a `+0xC` row slot, `str r0,[r4,#0xC]` at `0x0802538A`). Running the push first would hand the setter
`0x08028B70` (`str r1,[r0,#8]`) an uncreated / NULL row. Splitting the push into copy-without-setter
needs inserted code; the code region has no slack (pass 157). **Verdict: blocked.**
### 2b. creator measure-base swap - BLOCKED by the shared pad-base literal
The creator measures the seed buffer passed in `r0`. The pad computes it from a pc-relative literal:
`ldr r3,[pc,#0x10]` at `0x08025380` -> pool word `0x08025394 = 0x0200DE18` (pad base), then
`adds r0, r3, r0`. Probe `p19_shlit.py` verifies the **same** pool word also feeds the filler write
(`ldr r3,[pc,#0x70]` at `0x08025320`) and the NUL write (`ldr r6,[pc,#0x44]` at `0x0802534c`), plus a
fourth consumer at `0x080252B4`. All four loads resolve to `0x08025394`.

The filler-write target is `pad_base + 0x1E0 = 0x0200DFF8` (fixed offset; the `81 40` pair loop).
Repointing the literal toward the saved name `0x0200B154` would move the filler-write destination too:
the filler loop runs BEFORE the creator call and would overwrite `B154` (the saved name) before the
creator measured it. The filler write and the creator seed are coupled through the one shared literal
and cannot be separated without adding a pool word - no space.

Two further hazards, independent of the literal coupling, confirm a `B154` seed is unsafe on every path
that reaches creation: `B154` is populated only on the seeded RENAME path - on a new game it stays zero
(the pass-155 discriminator `B154[0] != 0`), so the creator would measure an empty buffer there; and a
resulting cap-0 row leaves the row/setter behavior at capacity 0 unverified (the current filler always
yields cap 4, never 0). Even a hypothetically clean repoint would regress the new-game path.
**Verdict: blocked.**
### 2c. setter-side re-measure - BLOCKED (and reduces to 2b)
The setter `0x08028B70` is `str r1,[r0,#8]` + a flag OR - no measure. It runs at f5435, long after both
the glyph-pool and width-pool allocations (both at f5419). Pass 152 already falsified forcing cap above
an already-allocated width (cap-bounded printer overrun -> BG stomp), and a re-measure at the setter is
after allocation, so it cannot re-run width allocation. The only "re-measure BEFORE width allocation"
variant is to make the CREATOR measure the name - which is exactly 2b, blocked by the shared literal.
**Verdict: blocked.**
## 3. Pool-A capacity (step 3, open since pass 155)
Read-watchpoint dumps of the glyph pool at `0x02010838` (bitmap word0 at `0x02010844`) on the RENAME
path (`work/gfx/p157/poolA_dump.log`):
- f5418 (pre-creation): bitmap word0 = `0x00000000` - all units free; a pool field holds 8, bounding the
  allocatable run to 8 positions.
- f5419: the creator's alloc (lr `0x080284CB`) sets bitmap bits 0,1,2,3 (HIT 6-9, `r3` = 1,2,4,8) -
  **4 glyph units** for the filler.
- f5420 (post): bitmap word0 = `0x0000000F`; the bound stays 8 (a constant, not a free-count).

So at f5419 there are **8 contiguous free glyph units** and an 8-unit alloc (what an 8-half-width name
row needs) fits **exactly**. At f5435 the row already exists (4 units used by the filler alloc) and the
push performs no allocation, so pool capacity is moot there. **Pool-A is sufficient; it is NOT the
binding constraint.** Caveat: an 8-unit alloc consumes the entire 8-unit pool, leaving 0 free - if any
other name-band row needed pool-A glyphs afterwards it would fail; the name band appears to be a single
row, unverified. (The width pool is a separate allocation via `0x080288E8`; pass 149 established 8
half-width glyphs render within the band.)
## 4. Verdict + fallbacks (step 4)
**The reorder is currently unhostable via any confirmed-safe mechanism.** No confirmed-safe cave (FF
clusters are build artifacts; close runs are unreferenced but not confirmable-safe without a render
proof), and every in-place shape is blocked (2a separate-function + row dependency; 2b shared pad-base
literal; 2c setter too late).

**Cheapest path forward (conditional):** a close-run cave - CR-2 `0x080725B7` (1989B, largest,
4bpp-tile-like border) is the leading candidate - hosting a `bl`-reachable trampoline that copies
`0x0200B154` into `0x0200DFF8` before the creator call at `0x08025386`. This REQUIRES a scratch-ROM
proof first: patch the cave, run every screen (name entry, menu, battle, kifu, options), and confirm no
render corruption, since the pointer scan cannot rule out tile-index references. The exact byte-level
patch (cave trampoline encoding, `bl` re-encode at `0x08025386`) is deferred until the proof confirms
the cave. Proof runs on a scratch ROM via `tools/mgba_run.py`, never `build.py`.

**Fallbacks if the cave proof fails or the reorder is deferred:**
1. **Ship the 4-char seed clip** (current behavior): an 8-char saved name displays as its first 4
   characters on the RENAME-seed path. Live typing is a separate boundary (pass 156: cap < 5, slot-5
   livelock) and out of this slice's scope.
2. **Widen the band / shrink the row font** so 8 chars fit at cap 4 - engine slice **closed negative**
   (pass 98 ruling 39; pass 100: no ROM byte carries the clip or a scale flag, the width lives only in
   the wram row table rebuilt per-frame).
3. **Deeper tilemap analysis** to confirm a close run is unused tile space (parse all tilemaps, check
   index references) - would upgrade CR-2..CR-5 from conditional to confirmed without a runtime proof.

## Dead leads recorded
- FF clusters as caves: build artifacts (JP base structured), not original free space.
- CR-1 as a cave: tilemap-like border, likely an active-tilemap gap - riskiest candidate.
- 2a same-byte-count state swap: the functions are separate, not a shared jump table; the row
  dependency forbids a naive reorder.
- 2b literal repoint: the shared pad-base literal couples the filler write with the creator seed; no
  space to add a pool word.
- 2c setter re-measure: runs post-allocation; reduces to 2b.
- Tail `0x08812F39`: refs land outside ROM (pass 157), unchanged.

## Repro
```
wsl -e python3 work/gfx/p159/p19_shlit.py    # shared pad-base literal coupling (2b blocker)
wsl -e python3 work/gfx/p159/p20_callers.py  # bl callers: push=1 site, creator=13, setter=6
wsl -e python3 work/gfx/p159/p4_caveref.py   # cave LE-u32 reference scan -> p4_out_jp/en.txt
wsl -e python3 work/gfx/p159/p13_cavewide.py # close-run border characterization -> p13_out.txt
```
