## Pass 216 (2026-12-18): class a record header - row entry frame only, proven reattempt, pokes inert, hook not landed

Slice: Class A record-header garble (open-bugs.md OPEN). Assignment: derive the real scene
gate (pass-210's gate hits name entry), land the clean fix class (runtime redraw of the
header cells from the WRAM row buffer 0x0200E000) or a correctly-gated variant of the held
approach (site 0x08025478 - proven hostile, pass-210), prove on emulator, pytest the gate.

### Repro state (no-hook scratch, record_panel route, f8400)
`work/gfx/p216/scratch_no_hook.gba` (tree build, hook stage NOT applied) + fresh
`work/routereach/rec8.sav` copy, `tools/mgba_run.py --route tools/routes/record_panel.txt
--frames 8400 --shot 8400`: header reads "Name AA" (value truncated at 2 glyphs) and
"/Ran[k]" clipped at the right screen edge; body rows ("Total 1W 0L 0D", "Tsum. 0 Comp.")
clean. Crops: `work/gfx/p216/nh2_8400_6x.png`. JP pair (`jp_f8200_3x.png`): "名前 AAAA /
ランク ★". So the per-character stack garble of the shipped build is NOT what the current
tree renders - the tree defect is truncation + clip, same root cause class (header cells
drawn once at entry with stale/short measurement).

### Live row-array map at f8400 (`work/gfx/p216/wram_f8400.bin`, base 0x02010838, entries at +0x5c, stride 0x1c)
- base header bytes: +0 = 0x01, +4 = 0x80 (gate byte: tilemap pass early-outs on lsls #31 of +0, i.e. bit7 = pass-active).
- e00 0x02010894: staged slot 0x020055d4, src 0x0200dff8 (row buffer), x=13 y=37, cap=7 lim=7, flag 0x14.
- e01 0x020108b0: src 0x0200e007 ("/Rank" at row-buffer +15), x=125 y=37, cap=5 lim=5 (5 glyphs at x=125 = 40px -> clips 160).
- e02-e04: src chain into row buffer ("Total...", ...), caps match strings -> body clean.
- row buffer 0x0200dff8 at f8400 fully composed: "Name " + 8xA + NUL + "/Rank" + NUL + pad + "Total  1W  0L  0D" + ... - the data is all there; the draw truncated.

### Producer disasm map (0x08028424, confirmed this pass)
picks a free entry (scan 0x17 entries), memset via 0x08007474, then `bl 0x08028a64` at
0x080284a8 counts the source string into three outputs (sp+8/+0xc/+0x10); cap(+0x12) =
A+B+C, lim(+0x16) = 4A+2B+C (pass-181 formula re-confirmed); staged "buf"(+0) = 12-byte
slot record allocated by 0x080049c4 (slot table at pool+0x7c, 0x7f entries - NOT glyph
data); writes +8 src, coords from arg pair, |= 0x13 into +0x1a. Count runs at entry, when
the row buffer is stale/short -> cap 7 for the header row; body rows count static strings
-> clean.

### Falsification battery (all no-hook scratch, pokes at f8000, shot f8400; crops under work/gfx/p216/)
- pk1: cap/lim/bit1/x pokes with WRONG halfword shift (cap landed in +0x10 bank) - no change.
- pk2: ramdump verified shift; flag byte re-consumed - no change.
- pk3: corrected shifts + gate poke 0x02010838 = 0x01 (wrong bit; gate is bit7) - no change.
- pk4: gate bit7 (0x81) + cap 0x18 + lim 0x30 + e00 bit1 re-set + e01 x=100 - **byte-identical header**.
Consistent with pass-181's P2/P3/P4 inert battery: the tilemap pass (0x08028758) and the
whole row system run ONLY on the screen-entry frame; mid-panel field rewrites (cap, lim,
put-x, flag bit1, gate bit7) are inert because the pass function is simply not called again.
=> the "re-set bit1 and re-blit after compose" fix class is DEAD without a code hook that
defers the entry draw of e00/e01 past the first row-buffer compose.

### Reachability scan (why no hook site could be derived statically this pass)
capstone linear-scan of 0x000000-0x0800000 (whole ROM, `work/gfx/p216/xref_scan.log` for
0x300000+; earlier in-session scans 0x0-0x300000): ZERO immediate `bl` callers of the
producer 0x08028424, stager 0x08028590, tilemap pass 0x08028758, blit 0x0802561c, setters
0x08028b70/80/a8, row-add 0x080283a8. LE pointer words to the same: none in ROM, none in
the f8400 WRAM dump. The entry-time call is indirect (blx rN / computed) from scene code
not statically resolvable with linear disasm. Row-base pool words exist only inside the
0x08028xxx family itself (0x283e0, 0x28538, 0x285ac, 0x28634, 0x286ac, 0x28750, 0x288d0,
0x289bc).

### What is NOT landed and why
- No hook stage shipped. The held pass-210 design (site 0x08025478, cave 0x0809FF30,
  work/qa/hold_record_hdr.tsv + tools/build_record_hdr_hook.py + tests) is UNCHANGED in
  the tree and still HELD (site hostile - pass-210; gate wrong - name-entry composer).
  test_record_hdr_hook.py / test_record_hdr_debug_cave.py still green on the held design;
  not updated because no landed design replaced it.
- Cave span NOT registered (nothing shipped).

### Next-pass lever (untested, budget stop)
The only hookable-looking window in the family is 0x080284a8-0x08028532 (producer body;
the 0x285D6 stager-window trampoline rendered free in pass-181). A deferral design would
hook the producer at 0x080284a8 for entry == 0x02010894 (gate r4) and skip/redo staging
after the first compose - but the entry caller never re-runs the producer (xref above), so
a skip must be paired with a self-triggered re-run from the per-frame side (setter window
0x08028b70/a8 or the stager loop), which needs an execution trace (pc/lr dump at entry,
e.g. mgba_run --probe with a pcbreak-style trace) to find the indirect caller. Do NOT
re-run the inert field-poke battery; do NOT re-scan static xrefs; both are proven dead here.
## Coordinator disposition (2026-12-18)

Held pass-210 state quarantined, tree returned to contract: `tools/build_record_hdr_hook.py`
and `docs/re/caves.tsv` reverted to HEAD (diff preserved
`work/gfx/p216_held/held_pass210_builder.diff`); the held `patches/record_hdr_hook.tsv` stage
unregistered from `tools/stages.py` and the TSV moved to `work/gfx/p216_held/`; `text/script.tsv`
0x68418 reverted to the decision-51 stopgap `N` (diff
`work/gfx/p216_held/held_pass210_script_row.diff`) - decision 51's undo to `Name ` is conditional
on a 0x0802561c cave landing, which has not happened. After quarantine:
`tests/test_record_hdr_hook.py` + `tests/test_record_hdr_debug_cave.py` + `tests/test_stages.py`
green on HEAD internals; the two `tests/test_textindex.py` reds are ReplayRepaint's un-catalogued
gfx_replay_label stage (same root cause, expected until its catalogue row lands).

Continuation dispatched to this agent on this entry's lever: producer-body hook at 0x080284a8 +
execution trace for the indirect caller, deferring e00/e01 entry staging past the first compose.
Acceptance: decision-53 real-rendering proof - scratch mgba shot on the record-panel route, 8x
vision read showing the full name value and "/Rank" unclipped; JP pair unchanged. The decision-51
undo (`Name `) rides the same landing only if it also fixes the label-wrap surface; otherwise the
stopgap stays. Do not re-run the poke battery or the static xref scan (dead per this entry).
## Pass 216 continuation (2026-12-19): site-0x25520 epilogue route FALSIFIED - hook still HELD
Continuation deviated from the dispatched lever and re-attempted the hook on the row-builder
epilogue family: site `0x08025520` (disassembled as `movs r0,#1; pop {r3,r4,r5}`), 4-byte
lr-safe B.W gate -> cave `0x0809FF30`, gate = scratch word at r6 == "Name" (0x65616D4E),
cap write to row-0 descriptor 0x02010894+0x12, producer re-draw call 0x08028425 with row
table r7+0x1E0. Builder rewrite preserved as
`work/gfx/p216_held/record_hdr_builder_site25520_falsified.py`; regenerated TSV held as
`work/qa/record_hdr_hook.tsv`; stage left UNREGISTERED in tools/stages.py; caves.tsv span
rows removed (registry back to HEAD).
### Falsification battery (record_panel route, fresh rec8.sav copy per run, tree scratch
builds; crops/frames under work/gfx/p216/, f7600 unless noted)
- tree control, no hook stage: CLEAN (2396 non-black samples of 2400).
- cave-only poke (site bytes original): CLEAN - the cave region is inert dead space.
- gate + replay-only cave (V0) and gate + cap (V1): FULL BLACK at f7600.
- full hook (gate + cap + producer): f8400 FULL BLACK (pass-212 symptom family).
- sentinel cave (unconditional store 0x5A5A5A5A -> 0x0203F000 + replay): `--findram 8000`
  EMPTY over the whole route - the cave NEVER executes.
- NOP-site poke (0x25520-0x25523 = 00 00 00 00, no branch): PARTIAL black (152 samples) -
  those bytes are load-bearing WITHOUT ever executing.
- pcbreak `--pc 0x08025520` from boot, 20M steps: ZERO hits.
### Reading
0x25520 is not an executable epilogue on this route: zero execution hits and zero sentinel
writes, yet corrupting its bytes (NOP or gate) changes the screen while poking the cave
alone is inert. The bytes behave as DATA (a table/blob adjacent to the 0x254xx code); the
"epilogue movs/pop" disassembly was a misread of that data. The whole 0x254xx-0x255xx
"epilogue" site family is CLOSED for hooking until an execution trace proves a live site.
Dead probes, do not re-run: sentinel/inert-cave bisect; pcbreak at 0x25520; NOP-site test;
cave-only poke.
### Tree at hand-off
Builder and caves.tsv at HEAD (post-quarantine contract); stages.py carries only the
other-agent pass-218 gfx_replay_label line; held TSVs: work/qa/hold_record_hdr.tsv
(pass-210 design) and work/qa/record_hdr_hook.tsv (pass-216 site-25520, falsified);
tests/test_record_hdr_hook.py + test_record_hdr_debug_cave.py + test_stages.py +
test_cave_map.py green. Next lever unchanged: producer-body hook at 0x080284a8 plus an
execution trace for the indirect caller (disposition above).
