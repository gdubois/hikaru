## Pass 193 - settled collapse fix probe
2026-12-17: D1 (ERASE DATA confirm) / D2 (match intro line 2) / D3 (door exit dialog) settled-pass
collapse. Slice off pass-192 (`docs/passes/pass-192-erase-dialog-probe.md`) and pass-191; parameter
A/B + scratch-cave experiments on the five pinned writers. Outcome: the settle producer is pinned to
the record writer 0x08072628's four coord/attr store halfwords (0x0807265C/60/68/6A) - NOP-ing them
on a scratch copy renders D1 and D3 settled frames fully clean and D2's lines 2-3 clean; D2's line-1
head regresses to checkerboard cells under the blanket NOP, so the candidate is DIAGNOSTIC ONLY and
no shippable patch lands. Every shot cited below was vision-read by this slice; verdicts quoted.
D1/D2/D3 stay ledgered open pending the coord-preserving re-layout fix.

## Method
- Scratch copy `work/gfx/p193/scratch.gba` (sha1 d76798357076ca9ea4495b5bcd16f9b25f2a0a3b = build);
  patches made as separate copies (`ab_nop_*.gba`), never into build/ or patches/.
- Routes: D1 `tools/routes/repro_erase.txt` (f5200 typed / f5400 settled), D2
  `tools/routes/repro_dialog.txt` (f18230), D3 `work/gfx/p176diag/r4.txt` (f9500; the
  `tools/routes/repro_door.txt` cold route is INERT for D3 - f9500 shot shows the room scene with
  no dialog box at all).
- Shots 3x-cropped (8,76)-(232,160) with PIL NEAREST; all vision-read this pass.
- EWRAM step trace via `work/gfx/p193/ewram_step.py` (record-ring window 0x02005F98+); VRAM map
  census from pass-192's `erase_vramfull{5200,5400}.bin` via `census.py`/`cmp_vram18.py`.

## Per-defect results
| defect | build | shot (this pass unless noted) | vision verdict |
|---|---|---|---|
| D1 unpatched settled f5400 | scratch | p191/repro192/D1/..._f005400_box3x.png (read this pass) | L1 `Initializing` + crushed overlap + `the`; half-height crushed middle run; L3 `are you sure?` double-drawn `sure`. |
| D1 OR-loop single NOP f5400 | ab_nop5550 | p193/ab_nop5550_gba_f005400.png (full frame, read) | Identical collapse signature to unpatched. |
| D1 OR-loop dual NOP f5400 | ab_nop5554 | p193/ab_nop5554_box3x.png | ALL BLACK - boot broken; the loop's stores are structurally required. |
| D1 mirror-store NOP f5400 | ab_nop_mirror | p193/ab_nop_mirror_box3x.png | PARTIAL: L3 `are you sure?` clean; L1 double-drawn fragment + L2 crushed clump persist. |
| D1 full writer NOP f5400 | ab_nop_recwriter | p193/ab_nop_recwriter_box3x.png | CLEAN: `backup. The` / `data will be completely` / `erased - are you sure?`. |
| D2 unpatched f18230 | scratch | p193/scratch_gba_f018230_box3x.png | L1 `Akari "Tsutsui taugh` + crushed `+` tail; L2 leading fragment + fused half-height crushed clump; L3 `re important:~` crushed/double-drawn tail. |
| D2 full writer NOP f18230 | ab_nop_recwriter | p193/ab_nop_recwriter_f018230_box3x.png | L2 `me that the opening` + L3 `stones are important.` CLEAN; L1 regressed: 3 checkerboard garble cells + `ui taught` (head garble absent unpatched). |
| D3 unpatched f9500 (r4) | scratch | p193/scratch_gba_f009500_r4_box3x.png | L1 `The game is ending.` clean; L2 `Plea` clean then crushed half-height run; L3 `Return` clean then `to title` double-drawn/overlapped. |
| D3 full writer NOP f9500 (r4) | ab_nop_recwriter | p193/ab_nop_recwriter_f009500_box3x.png | CLEAN: `The game is ending.` / `Please turn off the power.` / `Press B: Return to title`. |

## Measurements
1. Map census (typed f5200 vs settled f5400, native 0x20000 image): the BG map blocks at 0x18000+
   are rewritten WHOLESALE at settle (contiguous 1022-u16 span 0x18D50-0x1954C plus regular 7-u16
   per-0x10 row spans across 0x18xxx-0x1Fxxx); tile-data diffs confined to the atlas 0x16500-0x17Bxx.
   The 0x0F000 region is a consecutive u16 ramp (0x20..0x5D), identical typed-vs-settled - NOT the
   dialog map. The collapse is therefore a MAP-layer rewrite, and the record ring is the map source.
2. Record ring trace (window 0x02005F98+8k, ewram_step.py): at settle (a) the OR loop 0x08005548-58
   mutates recs0-3 byte5 0x07->0x03 (y-high byte); (b) the record writer (pc 0x08072660/6C/6E,
   lr 0x080727C1) re-stamps recs4-7 u16[1] to 0x8008/0x8028/0x8048/0x8068 (recs0-3's values, i.e.
   the stride restarts instead of continuing 0x8088+) and writes mirror words into [r4,#4]/[r4,#8];
   (c) at f5400 the traced window reads all-zero - the ring head has moved on.
3. Writer decode (0x08072628-0x0807266C): path A (0x72648-72660): `r0 |= 0x4000` (attr bit 14);
   pack `r0' = swap16(r0) | (r1 << 16)` with `r1 = 0x4000 | 0x4F`; `str r0',[r4,#4]`, `str r1,[r4,#8]`.
   Path B (0x72664-7266C): pops a raw pair, stores it to the same two slots. Record = 8 bytes =
   u16 tileA|attr, u16 tileB|attr, u32 coord/attr word: BOTH paths overwrite the coord field
   ([r4,#4]/[r4,#8]) with attr/mirror words - that is the geometry destruction.
4. A/B matrix: OR-loop byte5 value is pixel-INERT (single NOP f5400 identical) but its stores are
   structurally required (dual NOP = black boot). Mirror-path-only NOP = partial fix (D1 L3 clean,
   L1/L2 still crushed). All four coord/attr stores NOP = D1+D3 fully clean, D2 L2/L3 clean, D2 L1
   head garbled. Tile-data loops 0x08005140/0x08002E90/0x080037A0/0x08004280 and the 0x37E8
   pitch constants (r3=0x40 vs r4/r5=0x20) remain consistent with the atlas interleave (two 8px
   runs per 16px tile) but are NOT the settle producer: they run typed-vs-settled identically.
5. D3 trigger: `tools/routes/repro_door.txt` never opens the exit dialog (f9500 shot: room scene,
   no box); `work/gfx/p176diag/r4.txt` reaches it deterministically at f9500. r4 is the repro route.

## Root cause status
- D1: identified. Settle re-layout writer 0x08072628 overwrites the typed ring records' coord/attr
  fields with mirror/attr words; the settle DMA uploads the ring to the VRAM map; the crushed
  screen is the bad map. Proven by A/B (clean under store NOP).
- D3: identified, same writer (clean under the same NOP).
- D2: identified for lines 2-3 (clean under the same NOP). Line-1 head slots DEPEND on writer data:
  blanket NOP regresses them to checkerboard cells, so the writer carries legitimate re-layout
  information for some slot classes; the shippable fix must preserve it (coord-preserving re-stamp),
  not remove the writer.
- Open: exact correct coord word for the settle re-layout (the typed ring's pre-settle values are
  correct on-screen, so the fix target is "don't clobber [r4,#4]/[r4,#8] with the mirror pack" OR
  "supply the continuing-stride value"); which writer supplies the D2 line-1 head checkerboard
  avoidance; per-path single NOPs (A-only / B-only) not yet run.

## Patch proposal
- Diagnostic candidate (proven on scratch copy only): `work/gfx/p193/candidate_nop_recwriter.tsv`
  = NOP the four halfwords 0x0007265C/60/68/6A (2060/6160 -> C046); proven ROM =
  `work/gfx/p193/ab_nop_recwriter.gba`. NOT shippable (D2 L1 head regression).
- Shippable-fix direction (next slice): single-path NOPs A-only/B-only to separate which store path
  clobbers what; then a coord-preserving re-stamp (attr re-stamp kept, coord field left at typed
  value) proven on D1 f5400 + D2 f18230 + D3 f9500 (r4) before any patches/ entry.

## Probe scripts (work/gfx/p193/, gitignored scratch)
ewram_step.py (ring step tracer), dump_rings.py, dump_maps.py, cmp_vram18.py, census.py,
analyze_diffs.py, find_map_dest.py, probe_writers.py, probe_fifo.py, probe_settle_hist.py,
vram_timeline.py, diff_regions.py, disasm_writers.py (+ .txt), lits.py, introspect.py;
scratch copies scratch/ab_nop5550/ab_nop5554/ab_nop_mirror/ab_nop_recwriter.gba;
shots + 3x crops under work/gfx/p193/; candidate TSV above.