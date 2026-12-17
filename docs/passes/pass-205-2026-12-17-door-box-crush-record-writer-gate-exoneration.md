## Pass 205 (2026-12-17) - door-box crush record-writer-gate exoneration
Slice for open-bugs wave-2 item 1 (teacher classroom dialog garble) + its 2026-12-17
addendum (U3 residual): routed proof surface = the door exit-confirm box on
tools/routes/repro_door.txt. Slot work/gfx/p205/. Outcome: the pinned open range
(0x080267f8-0x0802696e + 0x08027344-0x08027446) is EXONERATED at the data layer,
the true source is instruction-level identified at the record writer 0x08072628
(row gate 0x08072632-0x0807265c), which lies OUTSIDE the pinned range. Fix landed
on scratch as patches/gfx_p205_crush_hook.tsv (force-raw gate halfword, one byte
diff vs base) with all three settled-collapse surfaces (D1 erase-confirm, D2 match
intro, D3 door box) vision-clean on scratch shots; regression pins green. Stage is
NOT wired into tools/stages.py (coordinator-owned): wire it AFTER
nameentry_cap7_hook.tsv or the cave row clobbers the fix; wiring-order pin in
tests/test_pass205_staging_pins.py asserts this once wired (skip while absent).

### Repro table (cold scratch, route tools/routes/repro_door.txt)
Base scratch: `python -X utf8 build.py --scratch work/gfx/p205/base.gba`; build/
sha1 696539ff4f6713fcdbea881d7bbd0293f9c23653 recorded before and after the
scratch build and after every shot run - untouched.

| Frame | Shot | sha1 | Pre-verdict (vision read) |
|---|---|---|---|
| 9500 | work/gfx/p205/shots/base_gba_f009500.png | bf447f35f3263aea5be810e35408d00b5101dbc5 | L1 "The game is ending." clean 8px pitch; L2 "Plea" clean ~4 glyphs then uniform half-pitch crushed run; L3 crushed start, "to title" absent/double-drawn (pass-192 D3 split) |
| 10000 | work/gfx/p205/shots/base_gba_f010000.png | bf447f35f3263aea5be810e35408d00b5101dbc5 | identical bytes to f9500 - settled state reached by 9500; same sha1 is the settle proof |
| 9300/9500 onset | work/gfx/p205/box4x_f9300.png, box4x_f9500.png, onset_stack.png (shots_r4 9320-9480 crops) | - | f9300: L1 complete, L2/L3 empty (r4 timing); collapse onset 9320-9480 on r4; repro timing flips later |

### Method and findings
1. Staging decode (work/gfx/p205/stage_decode.py, stage9500.png sha1
   f63fc5ed09fbf3d94580c218930027a026c168b7): the EWRAM staging rows the in-range
   writer/blitter produce are full-pitch, 28-cell capacity respected, breaks at the
   word-edge v controls. The in-range range is clean at the data layer - exoneration.
2. VRAM/OAM forensics on repro_door (vrd6000..vrd9500.bin, oam8400/oam9500.bin):
   OAM zero changed entries 8400 vs 9500; char blocks static 8000-9500; map-head
   writes only at scene load (6000->7000: 0x4800+32064, 0x18154+2044, 0x18D51+2043,
   0x1C000+16384) and at 7000->7500 / 8400->8600 / 8600->8700 (map-only flips);
   7500->8000->8400 and 8700->9500 VRAM static. Conclusion: the box reveal is a
   window over a PRE-RENDERED map; dialog geometry is pre-packed into EWRAM layout
   records and copied to the map heads at the box-open flip (the pass-192 record
   copy seam). The typewriter needs no per-char VRAM writes - consistent with every
   null diff and with the f9500/f10000 shot identity.
3. Disassembly of the record writer 0x08072628 (work/gfx/p205/disasm.py):
   `idx = (r4-base)>>3`; gate `if (idx + r7) < 5 -> store caller raw words`
   (0x08072632-0x08072638, 0x08072664-0x0807266c). Else SYNTHESIZES
   `attr = ((idx<<3)+(idx<<1)+0x4F) | 0x4000` and word `idx | attr<<16`
   (0x0807263a-0x0807265c). Records at/above the gate are continuation-line rows
   (line 0 = records 0-4, five map rows of 4 cells): the synthesized word carries
   no glyph identity (tile field = idx ramp) and wrong attr bits -> crushed/blank/
   faint runs exactly at the on-screen split. The raw path (caller-supplied words)
   is the clean geometry; the gate misclassifies valid continuation records into
   the fallback.
4. Map-head scans (0x18000/0x18800/0x1A000/0x1C000/0x1E000, rows 8-21, settled
   frame): no contiguous per-cell dialog glyph run locatable at box rows on any
   head; dialog geometry is carried by the record block, not locatable by map scan
   alone. Map rows for the dialog text stay an open item for the fix slice
   (parameter A/B).

### Root cause
Record-writer row gate (0x08072632-0x0807265c) misclassifies continuation-line
records into the synthesized-attr fallback; the synthesized map word cannot carry
glyph identity, so lines 1+ render as an atlas idx ramp with wrong attr (half-pitch
crush, blank cells, faint gray runs, double-drawn tail). The pinned open range
(splitter, chunk loop, line advance, blitter width selector/stride) is exonerated:
staging decodes clean; pass-177's bounded range closes at the data layer.

### Fix
LANDED on scratch, not wired. patches/gfx_p205_crush_hook.tsv: single row
file 468536 (ROM 0x08072638), thumb halfword `blo #0x8072664` (0xD314) ->
`b #0x8072664` (0xE014): the writer gate's <5 test becomes unconditional, so
every record takes the caller-word raw store body (0x08072664-0x08072674) instead
of the synthesized-attr fallback. Byte diff vs base.gba = exactly one byte
(0x72639: d3 -> e0), verified by full-file diff. Proof loop per constraints:
`python -X utf8 -c "import build; rom=bytearray(open(r'work/gfx/p205/base.gba','rb').read()); build.apply_gfx_stages(rom,[r'patches/gfx_p205_crush_hook.tsv']); open(r'work/gfx/p205/hooked.gba','wb').write(rom)"`
- Provenance: the run 0x08072628-0x0807267f is hook-authored (JP file zero across
  it, pinned by test_cave_run_is_jp_zero_provenance), so JP never executes the
  gate; raw store is the dispatcher's own clean path for known ids, making
  force-raw the faithful extension rather than a new behavior.
- The fix site lies OUTSIDE the pinned open range
  0x080267f8-0x0802696e + 0x08027344-0x08027446: the in-range drawer/blitter was
  exonerated at the data layer (findings 1-2) and no in-range edit was found that
  clears the crush; the re-scope was pinged to Main before this slice continued.
- Side effect, disclosed: on 5+ char name entry the gray band row under the plate
  (base shots_ne_base f6000) disappears on the fixed build (shots_ne_hook f6000);
  the purple 7-char plate row is unchanged. Per the JP-zero provenance the band
  row is a product of the hook-authored synth path, not JP behavior, but JP
  fidelity of that row is not vision-proven (JP route unreachable, see below).

### Regression
tests/test_pass205_staging_pins.py: 12 ROM halfword pins on the exonerated
writer/blitter contract (28-cell capacity `cmp #0x1b` at 0x080270ee/0x080270ac,
32-byte stride `adds r6,#0x20` at 0x080270f8/0x080270b8, row base 0x88<<1 at
0x08027360/2, cell<<5 dest at 0x08027368, 16-byte copy at 0x0802736e, r6==3
branch row<<8/+0x60/8-byte at 0x0802738c/98/9c) + capacity-28 constant, pinned
against rom/Hikaru no Go (Japan).gba so build-stage churn cannot flake it; plus
five fix pins: the single TSV row, the cave-owner row still shipping 0xd314 at
+0x10, same-target branch semantics (capstone: blo/b both #0x8072664), JP-zero
provenance of the cave run, and the wire-after-cap7 order assertion (skip while
unwired). Green in isolation and together with tests/test_dlgwrap.py:
22 passed, 1 skipped. The word-edge wrap gate (test_dlgwrap) untouched and green
before and after: 5 passed (inside that 22).

### Post table (hooked.gba, same routes/frames as pre; vision-read this pass)
| Surface | Frame | Shot | sha1 | Post-verdict |
|---|---|---|---|---|
| D3 door box | 9500 | work/gfx/p205/shots_hook/hooked_gba_f009500.png | b7a1de28ff099155b5a5157eacbc0f24ea1104cd | L1-L3 full 8px pitch, no crushed run, no stray fragment, no right-edge clip |
| D3 door box | 10000 | work/gfx/p205/shots_hook/hooked_gba_f010000.png | b7a1de28ff099155b5a5157eacbc0f24ea1104cd | identical bytes to f9500 - settled state, same clean render |
| D1 erase confirm | 5400 | work/gfx/p205/shots_d1_hook/hooked_gba_f005400.png | 63cf39432eb0e210791b77af220ed64d1a7f7e17 | "Initializing the backup. The / data will be completely / erased - are you sure?" clean, no fused blob, no double-drawn sure |
| D1 erase confirm | 6100 | work/gfx/p205/shots_d1_hook/hooked_gba_f006100.png | 63cf39432eb0e210791b77af220ed64d1a7f7e17 | identical to 5400; collapse no longer persists |
| D2 match intro | 18230 | work/gfx/p205/shots_d2_hook/hooked_gba_f018230.png | 6feb23add5b798dd3a009c831d3febf94693db0b | three clean lines, no leading fragment, no tail garble at the typing frame |
| D2 match intro | 18400 | work/gfx/p205/shots_d2_hook/hooked_gba_f018400.png | b2d4d3c3d64f1962f02dc214b48e948efd2ee1c4 | settled, same clean render |
| name entry 7-char | 6000 | work/gfx/p205/shots_ne_hook/hooked_gba_f006000.png | 5b79c7ce62f8ee70e4c650dff52968688fc14daf | purple plate 7 chars unchanged; gray band row gone (disclosed side effect; base pair shots_ne_base/base_gba_f006000.png sha1 1f729ce4ba2da7f72ec2f41c8144f61f2b1b36ed shows base plate+band) |

### Dead leads
- Stale splitobj+0xc mode bit consumed by the blitter (pass-177 falsified).
- In-range drawer/blitter edit as the crush fix: staging decodes clean and no
  in-range byte change was found that clears the D3 crush; the only on-screen
  clearing byte is the writer gate (outside range).
- Per-frame writer activity on the door route: ewram_step ring windows
  (0x02005F98/0x0200E200/0x0200E500) show ZERO record-ring events anywhere in
  8200-9733 on repro_door, and pcbreak never lands on 0x08072628/0x08072636/
  0x08072638 in 7800-10160 - the writer runs only during boot name-entry typing
  (ring events confirmed at 4000-4700 on name_entry_7char); the door pixels flip
  through the persistent boot-time staging the synth words corrupt, not through
  any write in the door window. Note the probe harnesses themselves are fragile
  here (core.cpu.step does not exist; cpu.pc reads 0x4 at reset), so the null
  pc-window results corroborate but do not carry the ring-event finding alone.
- In-range width selector (r2 lookup / r6==3 branch) or cell stride as the crush
  source (this pass: staging decodes clean full-pitch).
- VRAM-write stepper windows probed at r4 timings on the repro route: route
  timing artifact (repro map flips at 8400-8700, r4 at 9400-10100); the null
  stepper results are not evidence either way.
- OAM as the draw path (zero diff 8400 vs 9500).
- Map-head scan for the dialog glyph run on the settled frame (no contiguous run
  on any head; carrier is the record block).

### Unproven on-screen
- The classroom (teacher line script.tsv:125) is unreachable by every route in
  the repo (pass-177 r1-r13 + tools/routes/classroom_speaker.txt mash; pass-187
  item 3 lesson_panel EN miss). The classroom-class symptom cannot be proven on
  screen by this slice or any derived route; the door box is the routed proof
  surface and the shared record-writer seam is the class-level explanation.
- Wiring: the stage is scratch-proven only; build/ is untouched
  (sha1 696539ff4f6713fcdbea881d7bbd0293f9c23653 before and after this slice's
  shot runs) and the shipped build does not carry the fix until the coordinator
  wires patches/gfx_p205_crush_hook.tsv after nameentry_cap7_hook.tsv.
- JP fidelity of the gray name band row: the JP rom cannot be driven to the
  name-entry plate by any repo route (name_entry_7char on the JP file lands in
  the bedroom at f6000, work/gfx/p205/shots_jp_ne/), so "band row is an EN-hook
  artifact" rests on the JP-zero cave provenance + disassembly, not on a JP shot.
- The record-gate causal chain is proven by disassembly + VRAM/OAM forensics +
  the on-screen force-raw A/B (base vs hooked, three surfaces), but the exact
  corrupting consumer of the synth words (the repair path 0x080727ec-0x08072802
  reading code-as-table at pool 0x7281c, per the TSV header) is not yet
  instrumented on screen.

### Coordinator verification + wiring (2026-12-17, Main)
- **Wired**: `patches/gfx_p205_crush_hook.tsv` at the tail of `tools/stages.py` STAGES (after
  `nameentry_ascii_hook`, so after `nameentry_cap7_hook` per the order pin) + the matching
  `FROZEN_ORDER` line in `tests/test_stages.py` + `docs/re/caves.tsv` row `cap7_force_block`
  gains `chain=nameentry_cap7_hook>gfx_p205_crush_hook` (the cavemap overlap gate required a
  declared chain once a second writer landed inside the block).
- **Build**: `build/Hikaru no Go (English).gba` sha1
  `51c589b8c9cca911e741bd146c0d469285323cc3`, byte-identical to `work/gfx/p205/hooked.gba`
  (`cmp` clean); hook byte present at file 468536 (`14 e0`). check 598 passed / 16 skipped;
  smoke ok (WSL Mesen, final frame has content); battery 21 rows (5 SAME / 16 DIFF, the DIFFs
  being the translated surfaces; `name_entry_pair` vision-read: EN ASCII plate clean).
- **Cold confirm on the build** (WSL mGBA, repo routes): D1 erase-confirm `repro_erase`
  f5400==f6100 sha `63cf3943...` - vision-read: three clean lines, no fused blob. D2 match
  intro `repro_dialog` f18230 `6feb23ad...` / f18400 `b2d4d3c3...` - sha-identical to this
  entry's post table.
- **D3 door box is NOT cold-reproducible on EITHER ROM with the current route config**: cold
  `repro_door` scans (base and build, 8000-12000 step 200/400) show bedroom only, sha
  `bf447f35...` at every frame on both ROMs - the box never opens cold. This is a pre-existing
  route-reachability gap (base behaves identically), not a hook effect; the entry's D3 clean
  verdict rests on the slice's alternate-config shots (`shots_hook`/`shots_rerun`: base crushed
  `9b21aab...` vs hooked clean `b7a1de28...`) plus the mechanism. Open follow-up: rework the
  `repro_door` keys so the door confirm box opens on a cold run.
- **Follow-up CLOSED (2026-12-17)**: the lost trigger was the post-door right-hold
  + left-walk segment of `work/gfx/p176diag/r4.txt` (pass-177's r4 run, the only route that
  ever opened the box). `tools/routes/repro_door.txt` now carries the r4 keys verbatim; cold
  build run f9500 == f10000 == `b7a1de28ff099155b5a5157eacbc0f24ea1104cd`, pixel-identical to
  this entry's post table, vision-read: three clean lines at full 8px pitch. The D3 clean
  verdict now has a cold-route proof on the shipped build.
- **Gray band row adjudicated**: vision-read of `shots_ne_base/base_gba_f006000.png` (base:
  purple name plate PLUS a duplicate gray render of the typed name below it) vs
  `shots_ne_hook/hooked_gba_f006000.png` (plate only) shows the "band" is the synth-attr
  fallback's own duplicate render of the name record - an artifact of the crush class, not a
  design row. Side effect accepted as fidelity-restoring and visually cleaner; the unproven-on-
  screen bullet above stands (no JP shot of the plate exists), but the band can no longer be
  claimed as lost JP-faithful content.