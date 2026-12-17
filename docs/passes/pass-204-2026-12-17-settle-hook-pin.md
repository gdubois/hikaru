## Pass 204 (2026-12-17) - settle hook pin
2026-12-17: slice off pass-191/pass-192 (`docs/passes/pass-191-erase-dialog.md`,
`docs/passes/pass-192-erase-dialog-probe.md`), ledger D1/D2 from
`docs/passes/open-bugs.md` pass-192 block. SCOPE per coordinator decision:
**D1 + D2 only** (D3 door-box re-attributed to pass-205; DialogCrush landing
that hook concurrently). Slot `work/gfx/p204/`. Outcome: the four-loop
suppression hook is **mechanism-proven** (all four sites + full boot clean,
f100 = 00:1140) but the **suppression premise is falsified post-fix**: skipping
the settle loops leaves D1 with black holes at L2/L3 and D2 as a full-screen
tile mosaic. The settled pass is the sole on-screen renderer on these
surfaces - its output must be fixed, not skipped. Entry stays at
falsification for the fix; `work/gfx/p204/gfx_p204_settle_hook.tsv` ships as an
unwired, DO-NOT-WIRE pinned artifact. D1/D2 stay ledgered open for the
geometry-parameter slice. `tests/test_gfx_p204_settle_hook.py` pins the
artifact green (4 passed).

### Repro (cold, scratch base, WSL mGBA; pre-verdicts vision-read)
Base scratch `work/gfx/p204/base.gba` per constraint
(`python -X utf8 build.py --scratch work/gfx/p204/base.gba`); build/ sha1
guarded before/after (`work/gfx/p204/sha_before.txt`, `sha_after.txt`,
`sha_after2.txt`; identical 696539fff4f6713fcfbea881d7bbd0293f9c23653).
| surface | frame | shot | sha1 (first 12) | pre-verdict |
|---|---|---|---|---|
| D1 erase confirm | f5400 | work/gfx/p204/ctl/base_gba_f005400.png | eab7c7b30824 | L1 `Initializing` + crushed overlap + `the`; half-height crushed middle run; L3 `are you sure?` double-drawn `sure` |
| D1 settled | f6100 | work/gfx/p191/repro192/D1/scratch_gba_f006100.png | eab7c7b30824 | same signature settled (map rows repeat per pass-192 dump diff) |
| D2 match intro L2 | f18230 | work/gfx/p191/repro192/D2/scratch_gba_f018230.png | 9356a668ea05 | `+` tail garble + fragment + half-height L2 |
| D2 settled | f18400 | work/gfx/p191/repro192/D2/scratch_gba_f018400.png | (p191 set) | same signature settled |
Frames reconciled against repro-189/pass-192: D1 f5200/f5400/f6100,
D2 f17390/f18230/f18400 (routes tools/routes/repro_erase.txt,
tools/routes/repro_dialog.txt; no drift). D3 f9500/f10000 excluded from this
slice (pass-205).

### Hook mechanism (proven)
Gate = bit 3 of dialog flag byte 0x02010010 (0x00 typed / 0x6F settle window /
0x60 settled; pass-191 + re-probed). Site = manual Thumb 32-bit BL at the
loop inner head (all four heads verified as the row-loop `blt` targets in
disasm: 0x0800515E, 0x08002E82, 0x08003798, 0x08004294). Cave = 40B,
16-bit-only: push {r0-r2,lr}; flag check; set -> pop + bx loop-exit (skip the
row's record build); clear -> pop + displaced halfwords re-emitted + bx
head+4. Boot probes `work/gfx/p204/p204/bs3_L1..L4.gba` + full TSV scratch:
**all 00:1140 clean**.

### Encoding history (corrected)
- The BL site rule, brute-forced clean on loop2 (`bc_A..bc_G.gba`; only
  candidates C/F clean, byte-identical for this offset): `hw0 = 0xF000 |
  ((off>>11) & 0x3FF)`, `hw1 = 0xF800 | (off & 0x7FF)`, off = (dst-(src+4))>>1.
  Matches the ROM's own clean bl at 0x380C (off>>1 = 0x492 -> 0xF000/0xFC92).
- keystone's site encoding was therefore **correct** (its hw0 0xF06D = the
  winning imm10); the original hook failures (blmin2/blmin3/bb_bl) came from
  the **32-bit cave returns** (b.w / ldr-literal placement), not the site.
- The intermediate failures (first TSV generation) came from my own imm10
  split at bit 12 instead of bit 11: four garbage targets, boot 00:1040.
- bf2's "clean boot" was vacuous for loop2 (that loop does not run at boot);
  only loops 2/3/4 boot-discriminate - recorded so nobody re-trusts bf2.

### Post-fix vision (the falsification)
| surface | frame | shot | sha1 (first 12) | post-verdict |
|---|---|---|---|---|
| D1 | f5400 | work/gfx/p204/post1/scratch_gba_f005400.png | 2529a4380390 | L1 + `are you sure?` legible, but **black holes at L2/L3** where skipped rows left the box background |
| D1 | f6100 | work/gfx/p204/post1/scratch_gba_f006100.png | 05e47de46dc1 | same holes settled |
| D2 | f18230 | work/gfx/p204/post2/scratch_gba_f018230.png | 7330ca6c142f | **full-screen tile mosaic** - stale records, tiles never uploaded |
| D2 | f18400 | work/gfx/p204/post2/scratch_gba_f018400.png | 7330ca6c142f | identical mosaic |
Conclusion: the typed render is NOT left on screen under the settled pass;
the settled pass replaces the surface (that is why skipping leaves holes /
mosaic instead of a clean typed frame). The crush therefore lives inside the
settled pass's own geometry - consistent with the pass-192 dump diff
(duplicated map rows at pitch 1, atlas bytes repeating at 8-byte period =
halved row stride). Suppression cannot fix it; the geometry must.

### Cave / site ranges (cave bytes recorded per directive)
Sites: 4B at 0x0800515E, 0x08002E82, 0x08003798, 0x08004294.
Caves: 40B each at 0x08070938, 0x08070964, 0x08070990, 0x080709BC
(44B spacing, zero run 0x08070937-0x08070A3E). Disjointness vs
every other `patches/*.tsv` present at test time (incl. DialogCrush stages
if landed) checked by pytest `test_cave_ranges_disjoint_from_other_stages`;
site offsets grepped against all TSVs: no collision. Final disjointness at
commit is coordinator-checked per Main's instruction.

### Regression
`tests/test_gfx_p204_settle_hook.py` (4 passed, isolated): row count/order;
site rows equal the brute-forced BL rule and the base bytes; cave rows 40B,
16-bit-only (no 32-bit branch halfwords), literals (FLAG, exit, back) and
displaced re-emit verbatim; cave ranges disjoint from all other stages.

### Dead leads recorded
- Suppression / gate-skip of the settle loops: falsified post-fix above.
- keystone 32-bit site branches: **not** the poison (correct; see history).
- 32-bit cave returns under this mGBA: falsified (original hook hangs).
- imm10 split at bit 12: falsified (boot probes A/B/E/G).
- V1 asrs patch, drawer/blitter seam, WRAM data layer, re-layout writer:
  falsified pass-191/192 with evidence (not re-litigated).
- "Settle-only loops" premise: holds for the flag window, but the loops are
  also the sole surface renderer - gate semantics valid, skip semantics wrong.

### Next move (converged attribution, 2026-12-17 coordinator ruling)
The settled-pass geometry crush is re-attributed to the record-writer gate
(0x08072632-0x0807265c, pass-205): the gate mis-packs records >=5, i.e.
every continuation line, which explains all three crush surfaces as
multi-line dialogs with clean line 0 (D1 L2/L3 black holes, D2 mosaic, D3
L2/L3). DialogCrush is landing the record-writer fix there; this entry's
suppression falsification stands as the record that the four tile-upload
loops (0x08005140/0x08002E90/0x080037A0/0x08004280) are NOT the cause.
D1/D2 re-shoot pending the coordinator build after pass-205 lands.