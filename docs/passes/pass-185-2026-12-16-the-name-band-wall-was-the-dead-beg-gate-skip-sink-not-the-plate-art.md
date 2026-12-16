## Pass 185 (2026-12-16): the name-band wall was the dead beg-gate skip sink, not the plate art

### What the user saw
Wave-2 U1 (`build/only_4_chars.ss0`, ledger `docs/passes/open-bugs.md`): name entry caps input at
7 chars (pass-169 live-input matrix, `work/qa/p176/bed_sheet.png`) but the display band shows 5
cells; chars 6-7 render past the plate as empty-bracket markers on grey, so the screen reads as a
4-char limit. The dispatched fix slice was "widen/repaint the plate art to 7 cells".

### Premise check before probing (pass-178 pins + re-measure)
- Plate art x81-159 = 80 px = 8 cells at the shipped 10 px glyph pitch; the widen slice is
  falsified (pass 178) - the plate art is innocent and stays untouched.
- Pass 178's scratch (`work/gfx/nameband/scratch_before.gba`) predates the pass-179/180 fold chain
  (c30ff16), where its pin-only gate still ran the cave. On the current tree the wall was real
  again: scratch rebuilt at slice start (`work/gfx/p185/scratch.gba`, sha d7b2acb6) + route
  `tools/routes/name_entry_7char.txt` shows the 16 px engine layout - 5 cells inside the plate,
  6th/7th glyph past it on grey, 4-char band centered: exactly the user's shot.

### Root cause (disassembly of the shipped blob)
The gate blob at 0x08072790 (pass-180 freeplay gate, folded in by c30ff16) was assembled:

    push; str r0,[r4]; str r1,[r4,#4]; b done; ldr r5,[r4,#4]; <5 range compares>; bl cave; <pin>; done: pop

The skip sink (the hook site's original two stores) sits right after the push: EVERY entry, name
entry included, falls into it and returns. The five freeplay range compares and
`bl 0x08072628` - the pass-168s C3 pitch-10 cave that lays the 10 px name-band ladder - are dead
code. The band stays on the engine's 16 px layout: the 80 px plate holds 5 cells, chars 6-7 land
on the grey chrome. Freeplay rows still got their original stores (the sink's purpose), so the
in-match screens looked right and masked the dead gate; the beginner pin died with it.
Control-flow walk of the shipped bytes: 0/5 compares reachable from the entry.

### Fix (code-hook stage; no plate art; cap7 TSV untouched)
Reorder SRC in `tools/build_beg_oam_hook.py`: the skip sink is assembled AFTER the pin body
(pin ends `str r0,[r4]` / `b done`; sink `skip: str r0,[r4]` / `str r1,[r4,#4]`; `done: pop`).
Compares + cave now fall through from the entry; the sink runs only on the five range hits.
`patches/beg_oam_hook.tsv` regenerated (164 bytes; pool offsets unchanged, table_off 124).
`patches/nameentry_cap7_hook.tsv` untouched; plate art untouched (widen stays falsified).

### Live proof (scratch only)
- Scratch rebuilt: `python build.py --scratch work/gfx/p185/scratch.gba` (sha d1a11cda...).
- Route `tools/routes/name_entry_7char.txt`, shots 5480/5950/6000/6050 ->
  `work/gfx/p185/shots7b/`. Geometry probe: ink runs 81-122 (4 chars), 81-142 (6), 81-152 (7) -
  all inside plate 81-159 on the 10 px ladder, left-anchored exactly as the proven p176
  bed_sheet rows; zero ink right of the plate. Vision-read f6000: 7 clean A glyphs on purple,
  no grey brackets; f5480: 4-char band clean, plate/band composition screen-centered
  (bed_sheet row-1 geometry).
- Sanity for the gate's other two paths: `tools/routes/beg_page.txt` f13200 (pin live: labels +
  stones clean) and `tools/routes/freeplay.txt` f13600/f14000 (bar + speaker bubble clean, no
  smear) -> `work/gfx/p185/sanity/`. Vision-read clean.

### Tests
`tests/test_gfx_beg_oam_hook.py`: the gate-sequence pin updated to the fixed order
(`push, ldr` + five compare groups; pool/span indices shifted); new
`test_gate_entry_reaches_compares_and_cave` walks the shipped blob's control flow from
0x08072790 and requires the five compares, `bl cave` and the skip sink reachable, with the sink
not fallthrough-adjacent to the push. Mutation-checked: on the pre-fix HEAD bytes the walk
reaches 0/5 compares and the test fails; on the shipped bytes all five tests pass.

### Files
tools/build_beg_oam_hook.py, patches/beg_oam_hook.tsv, tests/test_gfx_beg_oam_hook.py,
docs/re/name-entry.md, docs/status.md, docs/passes/open-bugs.md.