## Pass 191 - erase dialog

2026-12-17: ERASE-confirm / match-intro / door-exit settled collapse - ledger open.

Slice scope: root-cause the settled-pass collapse of D1 (ERASE DATA confirm), D2 (match intro
line 2) and D3 (door exit dialog) from docs/passes/repro-189-erase-dialog.md. Outcome: all
three reproduced on the current build, root cause narrowed to one engine writer, and the
data layer **falsified** as a fix layer - so D1/D2/D3 ship **ledgered open** with the
measurement pack and next-slice pins below. No build/TSV change ships: a reflow stage was
built, A/B-proven inert against the defect, and reverted before commit.

## Reproduction on the current build (cold, WSL mGBA, scratch `work/gfx/p191/scratch.gba`,
sha1 d76798357076ca9ea4495b5bcd16f9b25f2a0a3b, default pipeline, no stage added)
| surface | route | shots (this pass) | vision verdict |
|---|---|---|---|
| D1 erase confirm | tools/routes/repro_erase.txt | erase191c/f005400, f006100 | L1 `Initializing` + crushed overlap + `the`; half-height crushed middle run; L3 `are you sure?` double-drawn `sure`; Yes/No plate clean. = pass-189 signature |
| D2 match intro L2 | tools/routes/repro_dialog.txt | dlg191/f017390, f018400 | L1 `Akari "Tsutsui taugh` clean, crushed middle run `t me that the opening`, L3 `re important.` double-drawn `import`. Same class |
| D3 door exit | work/gfx/p176diag/r4.txt (reconstruction attempt 1) | door191/f009500, door191c/f009500 | L1 `The game is ending.` clean; L2 `Plea` + crushed run; L3 `Return to title` double-drawn. = pass-177 door specimen |

D3 note: the seven inert probes of pass-189 were the wrong route family; `work/gfx/p176diag/r4.txt`
(pass-176/177: boot -> 4-char name entry -> bedroom -> walk right -> door A) reaches the door
box on the current build in one run. Reconstruction attempt budget spent here; surface measured.

## Falsified hypotheses (each with its measurement)
1. **Row-budget / line length.** Built a length-preserving reflow stage
   (tools/build_erase_reflow.py + patches/erase_reflow.tsv, byte-length NUL-padded, wired as a
   GFX stage, scratch-proven) collapsing the three lines to 39-41 chars: the erase box still
   collapsed (erase191/f005400, erase191b/zoom_f5400: L1 clean 10-12 cells then crushed run).
   Probe matrix: 36 chars clean (match-intro L1), 39 clean (match-intro L1 shape), 39/41 crushed
   (erase reflow A/B), 43 crushed (probe43), 50 crushed (probe50/probeL), 69/75 crushed
   (orig D2L2/D1). 39 clean in one slot shape vs 39 crushed in another => length is not the
   trigger. Stage reverted; strings not shipped (meaning loss for no gain).
2. **Speaker token.** Crush occurs on erase and door surfaces that carry no token.
3. **Down-arrow slot count.** 1-slot reflow and 3-slot originals both crush; the only clean
   settled line (match-intro L1, 2 slots) is clean at a length that also crushes as 1 slot.
4. **Two stagers blitting over the first.** The settled pass writes the layout entry table
   once (below); entries past the first four retain the typing pass's bytes except one flag
   byte, so no second full blit overdraws.

## Measurement pack (what the settled pass actually does wrong)
- WRAM dumps at f5200 (clean typing) vs f5700 (collapsed), repro_erase on scratch:
  work/gfx/p191/wram5200.bin / wram5700.bin (diff re-derivable; dumps not committed).
  - The line text buffer at 0x0200e154 is byte-identical in both frames: the stored string is
    fine; the collapse is purely layout/blit-side.
  - The settled pass rewrites an 8-byte-per-entry layout table at 0x02005b98: entries 0-3 go
    from `20 10 08+32k 00 04 00 01 00` (clean: width 0x20, glyph-tile stride 0x20, height 0x04)
    to `10 10 0c/1c 00 08/18 00 00 00` (crushed: width 0x10, repeating tiles 0x0c/0x1c,
    height 0x08/0x18); entries 4+ keep the clean bytes except byte 3 flips 0x00 -> 0x6c.
    This table writer is the squashed-run source and is NOT the chunk-head blit loop below.
- Disasm pins (work/gfx/p191/disasm_*.txt): width-class flag fn 0x08028c50 (JP leads 0x81-0x9f
  and half-kana 0xe1-0xef -> 1, else 0); glyph lookup 0x08028bc0 (EN tile 32 B via `<<5`, JP
  128 B via 0xbc stride); drawer chunk head 0x08026700-0x08026970 blits via 0x08027324 and
  advances the cursor +2/+1 cells by the flag; blitter 0x08027460-0x080274d0 with the r6==3
  branch, copy fn 0x080274c0 -> loop 0x08007438. pass-177's unclosed question still stands:
  which splitobj+0xc mode bit the r6==3 vs else branch consumes as the copy-width selector,
  and why chunk 2+ retains chunk 1's selector after the first 4 clean cells.

## Next-slice pins (ordered)
1. Find the writer of the 0x02005b98 entry table: tools/mgba_pcprobe.py only samples PCs
   (no write watchpoint); extend the bindings probe with a watchpoint on 0x02005b98 (u32 at
   the settled frame of repro_erase), or sweep the 0x08026800-0x08027500 consumer range for
   stride-8 stores into the dialog object whose base sits near 0x02005500.
2. Fix the width/copy selector at the code-cave layer once the writer is named; the data layer
   is closed by item 1 of the falsified list - do not retry reflows on these surfaces.
3. Proof gate: the three routes above, cold, every settled step shot read with vision;
   then a settled-frame pixel-invariant pytest (ink-row bands in the box region) ships with it.

## Regression tests
None ship with this slice: per the testing directive a pytest ships with a fix, and no fix
ships. A static row-budget gate was rejected because length is falsified (item 1); a pixel-
invariant xfail gate was rejected as fragile (ink-band threshold) until the writer is named.

## Code-cave attempt (Main directive: attempt first, ledger after a measured attempt)
- Writer pinned exactly: settled re-layout loop 0x08027E74-0x08027EF8, gated by bit 3 of the
  flag byte at 0x02010010 (flag window 0x6F opens at f5326, settle writer runs f5327);
  the loop hardcodes half-width geometry (width 0x10, tile 0x0c, stride 0x10, height sb*16-8)
  and rewrites the 0x02005b98 entry table; clean loop 0x08027E80-0x08027EA8 and copy bl
  0x8004c7c at 0x08027EF6 sit behind the same gate (bge 0x08027EFA).
- Falsification A/B on scratch ROM (work/gfx/p191/scratchA.gba = scratch.gba with the gate
  branch 0x08027E50 da53 -> e053, i.e. settle re-layout skipped unconditionally): settled
  frames are pixel-identical to the unpatched crush (work/gfx/p191/eraseA/ f5400/f6100,
  dlgA/ f18400, doorA/ f9500 vs erase191c/, dlg191/, door191c/). The writer table is NOT the
  pixel source; skipping it changes nothing on screen.
- Falsification B (data side closed for real): WRAM dumps at the clean typing frame f5200 and
  the crushed settled frame f6100 (work/gfx/p191/wr5200.bin / wr6100.bin) diff to ZERO bytes
  over 0x02005100-0x02005C00 (slot buffer + entry table region). Stored cells are identical in
  both frames: the collapse is call-geometry at the settled draw, never the stored data.
  Combined with the earlier reflow falsification (single-slot 39-char line crushes exactly
  like the 3-slot original, erase191b/), no data-layer fix exists for this class.
- Remaining seam (named, unclosed): the settled draw call chain. Drawer 0x08026700-0x08026970
  and blitter 0x08027324 are shared with the clean typing pass, so the wrong geometry must
  enter through caller-built state (stack cursor/stride struct or a second stager caller).
  This is pass-177's open range ("chunk 2+ retains chunk 1's selector after the first 4 clean
  cells"); closing it needs call-trace, not more static disasm.
- Staged tool for the next slice: work/gfx/p191/probe_blit.py - cave hook at ROM 0x3C2FD0 on
  blitter 0x08027352 (cmp r7,#0); while flag word 0x0203C000 == 1 it appends 48-byte records
  (lr, sp, class r7, glyph r1, stack words [sp+0x20..sp+0x40]) to 0x0203C100; window poked
  5328-5450 on repro_erase captures only the settled blit. Builder status at wrap: keystone
  pass-1 near-branch placeholders mis-encode at index 23 ('bne .Lsw' placeholder target out of
  keystone's accepted range); fix = assemble with keystone multi-line local labels instead of
  numeric placeholders. Cave bytes, hook site and parse path are otherwise verified by disasm.

## Ledger after this slice
- D1 (erase confirm) OPEN: settled-pass call-geometry collapse; data side and writer table
  falsified above; seam named to the settled caller of 0x08027324.
- D2 (match intro line 2) OPEN: same class, same seam (slot-overflow rows, not speaker token).
- D3 (door exit) OPEN: carried from repro-189 (route r4 reaches the surface at f9500; pixels
  L1 clean / L2 first-4-clean-then-crush / L3 double-draw; derived cold triggers inert).
- Regression tests: none ship (no fix shipped); the pixel-invariant pytest stays gated on the
  seam fix per the testing directive.
