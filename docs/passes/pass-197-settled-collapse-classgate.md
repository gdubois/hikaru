## Pass 197 - settled collapse classgate
2026-12-17: pass-196 follow-up. Goal: gate path B's store (0x08072668/6A) to head-class slots
only on the nopA baseline (A off at 0x0807265C/60). Outcome: the gate mechanism builds and is
proven inert-safe, but two targeted static rec-range gates both MISS the writer's live settle
recs and collapse to the p193 recwriter-nop state; the head/lead/tail classes that need opposite
B states share the same live rec set, so a rec-index gate at writer/caller granularity cannot
separate them. Dead leads ledgered with measurements; no TSV ships; D1/D2/D3 stay open.
## Method
- Candidate shape: nopA baseline + 2-halfword hook at 0x08072664 (`b cave; nop`) + Thumb guard in
  the zero-run cave at 0x08072674: `pop {r0}; pop {r1}; ldr r1,[pc,#12]; cmp r4,r1; bcc end;
  ldr r1,[pc,#12]; cmp r4,r1; bhi end; b 0x08072668; end: b 0x0807266C` with literals
  0x02005F98/0x02005FAF (probe 1) or 0x02005FD8/0x02005FEF (probe 2) at 0x08072688/8C.
  Built from `work/gfx/p193/scratch.gba` into `work/gfx/p197/{gatedB.gba, gatedB_head.gba}`.
- First cave build crashed to black at boot: cave halfwords were addressed by list index but
  assembled by byte address, so `bcc`/`bhi` landed on the 0x0000 pad and both `ldr` pools read
  zero. Fixed by explicit-address layout (10 halfwords + 2 aligned literals); verified by hexdump.
- Inertness controls (f5400, pixel-diffed): V1 = nopA only == V2 = nopA + hook + cave with the
  guard replaced by unconditional `b 0x08072668` (diff bbox None) => hook/cave mechanics are
  sound; any V1/V2-vs-gated delta is gate effect.
- Runs: WSL mGBA via tools/mgba_run.py on the scratch ROMs; routes tools/routes/repro_erase.txt
  (D1 f5400), tools/routes/repro_dialog.txt (D2 f18230/f18400), work/gfx/p176diag/r4.txt
  (D3 f9500). Every shot below vision-read this slice.
## Measurements
- gatedB f5400 == gatedB_head f5400 (pixel diff None) and both == work/gfx/p193/
  ab_nop_recwriter_gba_f005400.png (pixel diff None) => both gate ranges exclude ALL of F2's
  live settle recs; gated state == B-off-at-settle. p193's trace window puts F2's live recs at
  0x02005FB8-0x02005FD7 (recs 4-7 of the 0x02005F98 window), outside both probed ranges.
- B-off-at-settle state (gated shots, vision): D1 f5400 line 1 shows only its right run
  `backup. The` - the `Initializing the` left run is MISSING; lines 2-3 clean (`data will be
  completely`, `erased - are you sure?`). D2 f18230 and f18400: three checkerboard cells at the
  line-1 head, then `ui taught` single-drawn; lines 2-3 clean (`me that the opening`,
  `stones are important.`) - tail double-draw GONE. D3 f9500 fully clean (`The game is ending.`
  / `Please turn off the power.` / `Press B: Return to title`).
- B-on-everywhere (pass-196 nopA, carried): D1 line-1 left present but line-2 lead garbled
  (`a will be completely`); D2 head clean, tails double-drawn; D3 clean.
## Finding (why the classgate stops here)
B's stored value is correct for the D1-line-1-left / D2-head slot class and wrong for the
D1-line-2-lead / D2-tail class, so a per-class gate is the right shape - but both classes live
in the same live rec set (recs 4-7): flipping B off fixes the tail/lead class and breaks the
head class in the SAME rec range, so rec index alone is not the discriminator. Separating them
needs the caller's loop state or a record field (caller chain 0x0800717F -> 0x080093DB ->
0x08005E1D -> 0x08072765, gate block 0x080727C8-0x080727D6), which needs the ewram step trace
plus a map-DMA slot mapping; the trace machinery (work/gfx/p193/ewram_step.py and friends) is
not promoted to tools/ with a pytest gate, and per the keep-analysis-code rule this slice did
not lean on it. Next slice: promote the trace tool, map settle recs -> screen cells once, then
re-attempt the gate keyed on the caller loop counter (or the record's line field) instead of a
static address range.
## Artifacts
- work/gfx/p197/{gatedB.gba, gatedB_head.gba, v1_nopA.gba, v2_hookonly.gba}; shots
  gatedB_gba_f005400/f009500/f018230/f018400.png + *_box3x.png crops, gatedB_head_gba_f005400/
  f018230.png + gatedHead_*_box3x.png, v1_nopA_gba_f005400.png + box3x, v2_hookonly_gba_f005400.png.
- Vision quotes above are from gatedB_f005400_box3x.png, gatedB_f018230_box3x.png,
  gatedB_f018400_box3x.png, gatedB_f009500_box3x.png, gatedHead_f005400_box3x.png,
  gatedHead_f018230_box3x.png, v1_f005400_box3x.png (all read this slice).
- No candidate TSV: nothing proved end-to-end; D1/D2/D3 remain ledgered open.