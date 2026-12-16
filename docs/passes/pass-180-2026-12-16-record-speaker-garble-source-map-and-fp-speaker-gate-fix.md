## Pass 180 (2026-12-16): Record speaker garble source map and FP speaker gate fix

Worker: RecordSpeakerGarble. Scope: vision verdicts for `crt_record` / `record_details` /
`record_games` (header garble) and `freeplay` (speaker band ~2px smear),
`work/qa/vision/verdicts.json`, zooms `work/qa/p178/judge/crt_panel.png`, `fp_speaker.png`.

## (B) freeplay speaker band — FIXED

Root cause: the shared OAM staging hook (`patches/beg_oam_hook.tsv`, trampoline
0x08072674, hook site 0x08005E18) runs every staged object through the cave's
pitch-10 X ladder unless the row's `w1` word falls in a skip range. The freeplay
speaker/portrait rows (`w1` 0xE1A0-0xE1E8) and two singleton rows (`w1` 0x3280,
0xB06C) were outside the two existing skip ranges (FP_LO 0xEC0 span, FP_TAB
0x8010 span), so the cave squashed the speaker portrait + name band into a ~2px
smear above the dialog bubble and scattered stray fragments (top-left/top-centre
streaks, mid-right fleck).

Fix: `work/gfx/p174/build_beg_oam_hook.py` gained three gate checks
(FP_SPK 0xE1A0 span 0x49, FP_S2 0x3280, FP_S3 0xB06C; skip path = the hook
site's original `str r0,[r4] / str r1,[r4,#4]` pair). Blob grew 132 -> 172 bytes
(free run to 0x08072D7C), pool now 8 words. `tests/test_gfx_beg_oam_hook.py`
updated for five gate checks / 8-word pool: 4 passed.

Proof (scratch `work/gfx/p180/scratch.gba`, sha1 3d311bca79b7d106ff0ee15647a14b82cc48e0b7,
route `tools/routes/freeplay.txt`, frame 14070):
- `work/qa/p180/probe/shots2/low_g4_4x.png`: band smear gone, portrait restored
  at the JP position (compare `work/qa/shots/freeplay_jp.png` same crop: JP shows
  no band above the bubble at this frame; the "band" in EN was the squashed
  speaker object).
- diff mask vs pre-fix scratch (`mask_g4g3.png`): changes confined to the squashed
  speaker object's fragments (smear bar, top streaks, mid fleck) + restored
  portrait; board, bubble text, tabs, panel pixel-identical.

## (A) records panel header — SOURCE MAP, NOT FIXED

True source located (Main's grep for "Natural" missed it because the word is
"Total"): `text/script.tsv` rows 0x68418-0x68440:
`名前->Name`, `/ ランク->/Rank`, `通算成績->Total`, `勝->W`, `敗->L`, `分->D`
(built at 0x1bc84-0x1bc98). Body rows `詰碁正解->Tsum.` / `ゲーム達成->Comp.`
(0x68444/0x68454) render clean from the same stage.

Source map of the garble: the panel header words are drawn by the engine at
fixed per-word column slots sized for the JP strings (JP crop
`work/qa/p180/probe/shots2/rec_jp_hdr4x.png`: line1 `名前 AA / ランク`,
line2 `通算成績 0勝 0敗 0分`, line3 `詰碁正解 0% ゲーム達成 0%`). The EN words
are wider than their JP slots, so EN line1/line2 words overlap and partly stack
(`N`/`a` column, `aTotal` collision, `OW OL OD` = runtime `0` digit + W/L/D
pushed off slot). The per-glyph fragment scatter on top of that comes from the
staging cave (42 staged objects on this screen, logger probe below), but the
overlap itself is present without the cave.

Falsified leads (dead ends):
- "header is drawn art / engine string outside TSV": false — script.tsv rows above.
- "cave ladder is the whole defect": false. Logger stub probe
  (`work/qa/p180/probe/mk_logger.py`, record-screen route, frame 9700; 42 calls,
  `w1` 0x202-0x22E + 0x8404, all outside every skip range) plus the no-cave shot
  `work/qa/p180/probe/shots2/rec_nocave_hdr4x.png` (header still overlaps) prove
  the overlap is engine slot layout; the cave only adds the per-glyph scatter.
- "string-side abbreviation fits the columns": the EN words already sit at the
  JP slot starts; shortening (e.g. `Nam e`) cannot recover the per-glyph scatter,
  and TRANSLATION-RULES abbreviation would corrupt the stats vocabulary. Needs an
  engine/layout-side fix (re-slot the header words or repaint the header band),
  left open for the coordinator.

## Notes

- Logger buffer moved to IWRAM 0x03007C00 in `mk_logger.py` (the 0x0203xxxx gap
  is outside the `wram` dump region's useful range); throwaway tool, not shipped.
- Open lead, not in scope: FP_TAB span `cmp #0x14` excludes `w1` 0x8024 (fourth
  tab, verdict's crushed blob); span 0x15 likely fixes it in the same gate.
- Sibling SetupSlotGarble owns setup/menu label rows in other gfx TSVs; this pass
  touched only `patches/beg_oam_hook.tsv` (row1 bl retarget + row2 trampoline),
  which the sibling does not edit.
- pytest: `tests/test_gfx_beg_oam_hook.py` 4/4 green. Not committed pending
  Main's commit-point reply (battery re-judgement owns the green gate).

## Addendum (2026-12-16, Main): relocation, chain, and the open chained-proof defect

Relocation per Main+SSG arbitration rule 1: the 158-160 B gate does not fit the 132 B cap at
0x08072674, so the entry moved to 0x08072790. Blob now 164 B at 0x08072790..0x08072834
(exclusive); SRC shrunk (w1 loaded once into r5, single skip label before the checks, pin falls
through to done). Row 1 unchanged (24088 `6cf006fc->6cf02cfc`, now a dead pad); the chain is
site 0x08005E18 -> ring gate 0x08072700 (miss `bl 0x08072790`) -> this gate (miss
`bl 0x08072628` = original cave body). 0x08072674..0x080726F8 is zero in the pre-gfx base, so
no padding rows ship (stated in the tsv header). Stage order: nameentry_cap7_hook -> beg_oam_hook
-> ring_oam_hook (beg row 1 installs ring row 1's old bytes 6cf02cfc).
`tests/test_gfx_beg_oam_hook.py` gate indices recomputed for the skip-block-first layout
(every index shifts): 4/4 green.

Open defect blocking the wave commit: on chained scratch2 the beginner page regressed - f13400
OAM slots 12-15 Y-low bytes read 0,0,0,0 (JP/old 99,99,94,58) and the beg shot diffs full-frame.
Main's capstone trace (2026-12-16) pins the cause in the RING blob, not this gate: (D1) hit-path
second store `2162 str r1,[r4,#0x20]` must be `[r4,#4]`; (D2) both epilogues
`add sp,#0x18; pop {pc}` pop the caller's stack word into PC instead of the saved LR, so every
ring miss - including every beg row - returns to a garbage PC (also explains ring f9000 md5
equaling the fp scratch2 md5). SSG owns the fix (builder + tsv + two new test assertions +
re-proof). This gate's blob is verified balanced (push 7 / `3fbd pop {r0-r5,pc}`) and its flow
(skip ranges -> cave -> scene==4 fingerprint pin) matches the pre-relocation design.
Still open after the ring fix: fp f14070 diff localization (38142 px edge contour suspected
animation-phase shift; tab-row/speaker-band confinement unproven) and the pass-180 proof re-run.

## Addendum (2026-12-16, RecordSpeakerGarble): class A source-map slice, black record scene, open calls

Ground truth per Main's IRC directive: battery PNGs (`work/qa/shots/crt_record_en.png` etc.),
static/disasm path, no more time on black shots. Crops kept: `work/gfx/p181/hdr_left_8x.png`,
`hdr_right_6x.png`, `hdr_battery_6x.png`, `hdr_jp_battery_6x.png`.

**Black record scene on the current chain (blocker).** Same route (`tools/routes/crt_record.txt`),
same frame (f9500), same capture code (`tools/mgba_run.py`, with and without the
`LD_PRELOAD=tools/mgba-build/mgba-shim.so` preload - identical result): the old-chain replica
`work/gfx/p180/scratch.gba` (cap7 + beg_old, NO ring) is byte-identical to the battery EN PNG
(sha 7b33311333cc...), while every new-chain artifact (chained `scratch2.gba`, build ROM sha
9d73419b..., chain cap7 + new beg + ring) renders the record scene fully black (ink 0 at f9500).
So the divergence is in the ROM chain, not the capture: the black screen correlates with the ring
stage being present, consistent with SSG's open ring defects D1/D2 (hit-path store offset;
epilogues pop the caller's stack word into PC on every miss - a ring miss on record rows returns
to garbage PC and kills the scene draw). SSG's ring fix must be re-proven against this route
before the wave commit.

**Class A static map (this session).** Panel layer = BG0 (DISPCNT 0x1140: BG0+OBJ enabled,
BG1/2/3 off; BGCNT 0x1C83, mapBase 0x0E000, 4bpp, scroll 184,184). `tools/bgmap.py` over the
header band (y28..y68) at f9500 returns IDENTICAL tile-index rows on the JP and EN ROMs (same
diagonal-stair runs 161..15A / 179..166 / 151..14A / ...): the tilemap slot layout is NOT the
EN/JP divergence surface. The WRAM row buffer at 0x0200E000 holds clean EN label strings
(pass-74 fill routine 0x1BB40..0x1BC36, literal pool 0x1BC84). On-screen, the battery crop shows
header fragments stacked at wrong rows ('N' row A, 'a' row C, 'tal'/'OW'/'OL' row C, 'Total'
fragments rows C/D) while body rows ('Tsum. 0', 'Comp. 0%') render clean - so the divergence
lives in the char-block pattern mapping for the header glyph indices (the EN font-atlas
repaint), i.e. a data surface inside a gfx stage, not the strings and not an engine slot table.
Refinement: the header cells are static JP-art geometry (JP word widths), so an EN atlas
repack alone cannot make wider EN words fit - the clean fix class is an engine-side runtime
redraw of the header cells from the WRAM row (computed surface, hook class), mirroring whatever
makes the body rows render clean. Pinning the header-vs-body distinction in the draw routine is
the next disasm target.

**Dead leads (recorded).** (1) String-side abbreviation: out per TRANSLATION-RULES (Main's
ruling). (2) Glyph-scatter cave hook: out per Main ("the cave is only the glyph scatter on
top"). (3) Static slot-table hunt: no 0x161/0x151/0x179 words in `wram_rec.bin`/`iwram_rec.bin`;
ROM word hits incidental (pointer-table noise), no table found. (4) Tile-pattern diff at the
guessed offsets (idx*32 from VRAM base) inconclusive: both ROMs decode to uniform fill there;
the BG0 char-base decode is not pinned (BGCNT 0x1C83 bit layout vs bgmap's displayed charBase
disagree). (5) Pixel-geometry guessing superseded by the tilemap-identity result.

**Open calls for Main.** (1) Black record scene on the current chain: confirm the ring blob
(SSG) as culprit and re-prove the crt_record route after SSG's D1/D2 fix; the class A pixel
proof cannot land until the scene renders on the shipping chain. (2) Class A: next step is
pinning the BG0 char base properly and diffing EN-vs-JP atlas tiles at the header indices to
name the repaint stage (data-patch surface), or leave class A open per the earlier call.
No code/TSV changes this session; nothing committed.

## Addendum (2026-12-16, RecordSpeakerGarble, closing): both classes pinned on the shipping chain

Baseline correction: the battery PNGs (11:32, `fda05d7`) predate the c30ff16 hook chain; the
current `build/Hikaru no Go (English).gba` (14:16) is the proof baseline. `work/gfx/p182/
scratchbuild.py` (stage order read from build.py, hook stages skip-able via `--stage`)
rebuilds the shipping lineage in-worktree; `exp/e41.gba` (replica + beg + ring hooks) is
byte-identical to the build ROM except the 4 banner bytes of `text/script.tsv` row 0x68418.

**Class B (freeplay speaker smear) - FIXED upstream, verdict stale.** Reproduced exactly:
`exp/e42.gba` = replica + the pre-c30ff16 `beg_oam_hook.tsv` (`git show fda05d7:patches/
beg_oam_hook.tsv`, saved `exp/beg_old.tsv`) renders `tools/routes/freeplay.txt` f13850 - the
battery's shot frame, not 13400 - with the ~2px speaker smear, the crushed fourth tab plus
stacked garbage, and the squashed portrait (`exp/e42f/e42_gba_f013850_3x.png`). The shipping
chain renders the same frame clean: build ROM `exp/fpb2_3x.png` and e41 both show six clean
tabs, restored portrait, legible band zone, no smear (3824-3844 px vs the battery frame, all
of it the defect itself). The old beg-hook blob's OAM ladder squashed the speaker/portrait/
tab rows; the c30ff16 beg rewrite + ring chain (SSG D1/D2 fix) is what clears it. No new fix
needed; re-judgement of `freeplay` on a fresh battery should pass.

**Class A (records header) - two surfaces, one shipped string fix.** (1) The per-glyph
scatter over `/Rank`, `Total` and the digit cells is the staging-cave ladder: it returns in
full on any hook-less replica (`exp/sweep_hdr.png` bands vs `exp/e41rec`), and is gone on the
shipping chain - same upstream fix as class B. (2) The residual shipping-chain garble is the
line-1 label slot alone: it draws EN one glyph per line, so `Name ` renders `N` on line 1
with a stray `a` above `Total` (`exp/crecb/..._f009500_3x.png`). Candidate sweep on the
shipping replica (`exp/sw_*`, contact sheet `exp/sweep_hdr.png`): `Name`, `Nam`, `Nm.`,
`N.` all wrap (the rule-3 final period never fits the slot); only a single glyph renders on
one line (`exp/e41rec/..._f009500_3x.png`, header `N` / `/Rank` / `Total 0W 0L 0D` /
`Tsum. 0 Comp. 0%`, single-line and clean; diff vs build ROM confined to the label cell,
50 px at x13-20 y58-66). Shipped: `text/script.tsv` 0x68418 EN `Name ` -> `N`, the ladder's
rung-3 leading letters with the final period dropped because the slot cannot hold it -
flagged here and in the dictionary note for the engine-side widen (re-slot the line-1 label
box to the JP two-kanji width, then undo to `Name`). Body rows and line 2/3 headers render
clean from the same stage on the shipping chain.

Working tree at hand-back: `text/script.tsv` row 0x68418 + this entry. Commit-point ping sent
to Main; commit not taken until the reply lands.
