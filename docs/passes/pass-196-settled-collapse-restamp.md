## Pass 196 - settled collapse restamp
2026-12-17: per-path single-NOP A/B on the settle record writer 0x08072628 (paths A = swap16 mirror
pack stored to [r4,#4]/[r4,#8] at 0x0807265C/60; B = raw popped pair stored to the same coord field
at 0x08072668/6A), plus a stride-origin pool-shift candidate. Outcome: **no single-path NOP
satisfies both acceptance goals** - path B's store is simultaneously the carrier of the legitimate
D2 line-1 head data (B-off => checkerboard head) and the producer of the D1 line-2 lead garble
(B-on + A-off); path A's store produces the crush class. The stride origin is pinned (writer pool
0x08072670 = 0x02005FD8, off = r4 - base, caller gates recs 4-7); a -4-record pool shift changes
the damage pattern but does not clean D1. No candidate TSV ships: nothing proved end-to-end on all
three defects. D1/D2/D3 stay ledgered open; the shippable fix needs per-slot-class coord values at
the writer's inputs, not store removal. Every shot cited was vision-read this slice (p193 shots
carried from the same session's pass-193 reads, verdicts quoted).

## Method
- Scratch copies under `work/gfx/p196/`: `ab_nopA.gba` (0x0807265C/60 -> C046), `ab_poolB8.gba`
  (pool word 0x08072670: 0x02005FD8 -> 0x02005FB8). Path-B-only NOP = pass-193's
  `work/gfx/p193/ab_nop_mirror.gba` (0x08072668/6A -> C046). Blanket = pass-193's
  `ab_nop_recwriter.gba` (all four).
- Routes: D1 `tools/routes/repro_erase.txt` f5400; D2 `tools/routes/repro_dialog.txt` f18230;
  D3 `work/gfx/p176diag/r4.txt` f9500. f10000 not shot this slice (f9500 separates the builds).
- Shots 3x-cropped (8,76)-(232,160) PIL NEAREST under `work/gfx/p196/`.

## A/B matrix (vision verdicts)
| build | D1 f5400 | D2 f18230 | D3 f9500 |
|---|---|---|---|
| unpatched (p193 shot) | crushed: L1 `Initializing` + overlap tail, crushed middle run, L3 double-drawn `sure` | L1 clean head + crushed `+` tail; L2 fused crushed clump; L3 crushed tail | L2 `Plea` + crushed run; L3 double-drawn `to title` |
| nopA (A off, B on) `nopA_f005400/018230/009500_box3x.png` | L1+L3 clean; L2 lead garble: `a will be completely` | head CLEAN `Akari "Tsutsui`, no checkerboard; tails double-drawn (`taugh`+`hat the`, `open`+`hat the opening`); L3 clean | FULLY CLEAN: `The game is ending.` / `Please turn off the power.` / `Press B: Return to title` |
| nopB (A on, B off) `nopB_f018230/009500_box3x.png` + p193 `ab_nop_mirror_box3x.png` | PARTIAL: L3 clean; L1 double-draw + L2 crushed clump persist | CHECKERBOARD x3 head + `ui taught`; L2 `me t` + crushed clump; L3 crushed tail | unpatched signature persists: L2 `Plea` + crushed run; L3 double-drawn `to title` |
| blanket (A+B off) (p193 shots) | FULLY CLEAN | L2 `me that the opening` + L3 `stones are important.` clean; L1 head = 3 CHECKERBOARD cells | FULLY CLEAN |
| poolB8 `poolB8_f005400_box3x.png` | still crushed, pattern changed: L1 double-drawn fused line, L2 fused + `tely` fragment, L3 clean | not shot (D1 failure kills candidate) | not shot |

## Task 1 verdict
- (a) D2 line-1 head clean WITHOUT checkerboard: only **nopA** (path B store present). nopB and
  blanket both render the checkerboard head => B's store carries the head slots' legitimate data.
- (b) D1 + D3 fully clean: only **blanket**. nopA fails D1 (line-2 lead garble `a will be`);
  nopB fails both. nopA does clean D3 fully.
- => No single-path NOP meets (a) and (b). Clobber classes measured: A-store = crush class
  (D1 L1/L2, D2 clump, D3 L2/L3); B-store = D1 L2 lead garble + D2 L2 double-draw when A is off,
  yet its removal = checkerboard head; i.e. B's value is correct for some slot classes and wrong
  for others.

## Task 2 verdict - stride origin + coord-preserving design
- Writer decode: `off = r4 - base`, base = pool word at **0x08072670 = 0x02005FD8** (identical pool
  feeds the caller gate at 0x08072818); stored coord = `swap16(off*8) | (((off*80 + 0x4F) | 0x4000)
  << 16)`; caller (0x080727C0-0x080727D6) range-gates the call to rec index (r4-base)>>3 in [4,7].
  The stride "restart" at recs4 is therefore the writer computing geometry from a base that makes
  recs4-7 look like recs0-3 to the off math - OR the ring head having moved (p193 measured the
  traced window all-zero at f5400, head moved).
- Pool-shift candidate (-4 records, 0x72670 D8->B8): damage pattern changes (D1 L3 becomes clean,
  L1/L2 fuse differently) but D1 stays crushed => DEAD LEAD, measured above.
- Coord-preserving re-stamp: a byte-level variant that keeps B's store (head slots) while
  neutralizing both clobbers is NOT constructible from the measured semantics: with A off, B-on
  garbles D1 L2 lead; with B off, head checkers. The fix needs the writer's INPUTS fixed per slot
  class (typed coord vs re-wrapped coord), i.e. at the caller chain 0x0800717F -> 0x080093DB ->
  0x08005E1D -> 0x08072765, which is outside this slice's byte-patch reach. LEDGERED OPEN.

## Dead leads ledgered
1. Pool-shift -4 rec (stride-origin byte fix): pattern change only (shot above).
2. Single-path NOPs: attribution matrix above kills each as a shippable fix.
3. D3 f10000 not needed: f9500 separates builds cleanly in all four builds.

## Probe scripts
This slice used no p193 probe scripts (inline hexdump/patch + tools/mgba_run.py + PIL only), so no
promotion into tools/ was required. Scratch artifacts: `work/gfx/p196/{ab_nopA.gba, ab_poolB8.gba,
nopA_*_box3x.png, nopB_*_box3x.png, poolB8_*_box3x.png}` + the run PNGs beside them.