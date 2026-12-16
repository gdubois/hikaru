## Pass 179 (2026-12-16): Setup slot garble - source map and OAM gate chain

Owner: SetupSlotGarble. Scope: the 7 vision-FAIL board-setup/menu screens of the 2026-12-16 battery
(`work/qa/vision/verdicts.json`, zooms `work/qa/p178/judge/`). This pass is ANALYSIS + FIX DESIGN
landed; the pixel/TSV implementation (builder + scratch shots + pytest) is the remaining step, spec'd
below byte-exact so it can be executed without re-recon. Sibling: RecordSpeakerGarble (pass-180),
chain order agreed with them in-thread 2026-12-16 (their trampoline 0x08072674 stable, 132-byte blob
ends 0x726F8, zero run to 0x72D7C reserved for mine at 0x72700).

## 1. Per-slot source map

| slot (screen / defect) | source | fix | status |
|---|---|---|---|
| match_setup: crushed white run above BOARD | OAM staging slots s=11..15 (k=3..7) on the ungated pass-168s pitch-10 cave (`bl` at 0x08005E18, cave 0x08072628); staging w1 = 0x9880/0x9884/0x9894/0x99A0/0x99A8 | gate-chain stage (below): original two stores on hit | designed |
| komi_values: crushed run above BOARD | same cave, s=11..15; w1 = 0xA9A0/0xA9A8/0xA8A0/0xA8A8/0xA8B0 | gate-chain | designed |
| komi_values: vertical K/I/MI column beside stone | NOT reproduced: 8x judge crop (komi_kimi.png) shows bare grid; OAM dumps at the battery frame show no such column | no fix; verdict refinement already dropped it | closed |
| komi_values: PRISONERS chip clips word (bottom-center) | canvas `0x4E9434+0x180` (3x 16x16 4bpp OBJ canvases at boxes (139/149/156,142), objmap of f24380, `work/gfx/p179/dumps2/KM_*`), painted by `patches/gfx_matchlabels.tsv` row `5149748` (384 B); the 5x7 GLYPHS set needs gap 0 for 8 letters in the 48 px chip and the outline then fuses the word into one black band (the "crushed run") | landed: rec[7]=4 (4 px caps, `tools/gfx_matchlabels.py` FONT4 branch): 8 glyphs at pitch 5 = 39 px centred in the 48 px chip with 1 px gaps the outline can sit in, 6 px caps | landed |
| hcap_values: crushed run above BOARD | cave, s=11..15; w1 = 0x9880..0x99A8 family as komi | gate-chain | designed |
| hcap_values: PRISONERS crushed bottom-center under cursor | cave, s=12..15; w1 = 0x1AE0/0xA880/0xA890/0x9840 | gate-chain | designed |
| match_tabs: 4th tab "two overlapping strings" | two parts: (a) tab row s=14..19 (w1 0x8010..0x8024) ladder-crushed = SIBLING's gate range (fp tab row); (b) "tail next to brush icon" = cave ladder on s=9..13 (w1 0xE1A0/0xE1A4/0xE1A8/0xE1E8/0x3280) landing on the tab boxes; the brush/pen stroke itself is JP art (present in JP shot) | (a) sibling; (b) gate-chain adds the 0xE1A0-0xE1E8 + 0x3280 ranges | designed |
| freeplay: 4th tab crushed blob | tab row s=14..19 w1 0x8010..0x8024 (fp frame f14220 OAM dump) | SIBLING's gate range | sibling |
| freeplay: stacked garbage next to GIVE UP | cave ladder on s=9..13, same w1 as mt (0xE1A0..0xE1E8, 0x3280), boxes (89..129, 2..129) on-screen | gate-chain | designed |
| beginner_page: WARNING crushed / 4th glyph H instead of N | OBJ canvas `0x4EF3A4+0x400` (32x64, rows 28..43 = y100..115), painted by `patches/gfx_begpage.tsv` row `5174180` (1024 B whole canvas): one-line 3-px set stretched sy=2 (12 px tall slivers) and its N middle bar reads as H at any scale | landed: rec[5]=4 (4 px caps, `tools/gfx_begpage.py` FONT4 branch) with the word stacked WARN/ING: 19 px wide, 6 px caps, 14 px tall in the 16 px chip, 1 px gaps | landed |
| beginner_page: bottom-left GAME SETUP double-draw | 8x judge crop + 6x crop of battery shot show a single clean line; OAM f13400/f13700 EN==JP | no fix (runtime confirmation owned by this slice: confirmed clean) | closed |
| multiplayer: crushed run under the 'A' slot | cave on s=8..14 (link-setup rows); w1 = 0x108..0x10E (EN tile words) | gate-chain | designed |
| freeplay_panel: 'GAMIE' GAME header | DROPPED by Main 2026-12-16 (8x fp_head.png single-drawn clean); fp s=8..15 ladder sits at y=164/180, off-screen | no fix | closed |

## 2. Gate-chain design (patches/ring_oam_hook.tsv, NEW stage file)

Cause: the pass-168s C3 pitch-10 cave fires on every scene; it is legitimate only for the
name-entry band/key-hide (staging w1 0x2C0-0x2DC / 0x738-0x7D8 / 0xB4xx / 0x50xx / 0x60xx,
measured `dumps2/WRAM_ne_4000.bin`, `WRAM_ne_6300.bin`). Everything else with a corrupted w1 set
below is collateral. The cave indexes staging slot s via k=(r4-0x02005FD8)>>3 and the cave's own
gate admits only k in [0,7] ((r4-base) <= 0x3F), so the whole defect lives in s=8..15.

My trampoline at 0x08072700 (zero-run verified in scratch + JP rom), chained BEFORE the sibling's
0x08072674 trampoline (my stage's row 1 old bytes = their row 1 new bytes `6cf02cfc`):

- `push {r0,r1,r2,r3,r4,lr}`; gate, in order: k=(r4-0x02005FD8)>>3 in [0,7] (`subs/lsrs/cmp #7/bhi`);
  scene halfword 0x02007D5E != 4 (beginner page keeps the sibling pin); then w1=[r4+4] against the
  range table (lo,span halfword pairs, loop with pool-resload end cmp):
  `0x108+7, 0x3280+1, 0x9840+1, 0x9880+0x15, 0x99A0+9, 0xA880+0x31, 0xA9A0+9, 0x1AE0+1, 0xE1A0+0x49`
- hit: `ldr r0,[sp]; ldr r1,[sp,#4]; str r0,[r4]; str r1,[r4,#4]` (the site's original stores,
  r0/r1 untouched because the cave is never called on the hit path); epilogue `add sp,#0x18; pop {pc}`.
- miss: `bl 0x08072674` (sibling trampoline: beg pin + fp gate + cave unchanged); same epilogue.
  r4/r5-r11 stay live across the chain (sibling uses r0-r4, lr only).
- No fingerprint check: the fingerprint is a cave OUTPUT, unreadable before the cave runs; the
  w1+scene+k gates are static per scene and disjoint from every legitimate cave user and from the
  sibling's 0xEC0-0xED4 / 0x8010-0x8024 ranges (verified against all measured wram dumps: ms, mp,
  mt, fp, fpnl, km, hc, beg EN+JP, ne f4000/f6300).
- Stage rows (3-col apply_tsv): `24088  6cf02cfc  <bl 0x72700>`; `468736  <zero x len(blob)>  <blob hex>`.
  ORDER: after patches/beg_oam_hook.tsv (their row 1 installs 6cf02cfc) and after
  patches/nameentry_cap7_hook.tsv. Main wires the stage into build.py; this slice never touches build.py.
- Builder: work/gfx/p179/build_ring_oam_hook.py, keystone+capstone in WSL (same pattern as
  work/gfx/p174/build_beg_oam_hook.py: placeholder pc-relative ldr + patch_ldr imm8 rewrite);
  proof ROM = work/gfx/p179/scratch_ring.gba (scratch.gba + this stage only; scratch.gba already
  carries cap7+beg hook, 24088 = 6cf02cfc verified).
- pytest: tests/test_ring_oam_hook.py mirroring tests/test_gfx_beg_oam_hook.py; must catch (a) a
  missing scene!=4 guard (would undo the beginner pin), (b) a gate range overlapping a sibling or
  name-entry range, (c) hit path storing clobbered r0/r1 (stores must read the pushed copies),
  (d) bl target not the trampoline.

## 3. Verification plan (remaining step)

1. Build scratch_ring.gba; routed shots (tools/mgba_run.py) at the battery frames: match_setup,
   match_komimap f24380, match_hcapmap f24380, match_tabs, freeplay f14220, multiplayer, beg_page
   (after the gfx_begpage row repaint); 6x crops per slot.
2. Pixel-diff each shot vs the pre-fix battery shot OUTSIDE the slot box: zero diff elsewhere.
3. Re-run objmap/OAM dumps at the same frames: corrupted ladder slots (X==79+10k) gone, JP positions
   restored (e.g. mp #8-14, ms #11-15, fp/mt #9-15).
4. pytest green; commit-point ping to agent://Main; sibling ping already exchanged (chain confirmed).
## 4. Builder defects D1/D2 (Main capstone review 2026-12-16) and the fixed emit

Main disassembled the shipped blob: (D1) the hit path's second store emitted `2162
str r1,[r4,#0x20]` instead of the spec'd `str r1,[r4,#4]` (clobbered the entry four slots
ahead); (D2) both epilogues emitted `06b0 00bd` (`add sp,#0x18; pop {pc}`) which skips the
six pushed words and pops the CALLER's stack word into pc - every hit/miss returned to
garbage (the beg-page full-frame regression and the ring-f9000 == fp md5 coincidence on
scratch2). Fixed in work/gfx/p179/build_ring_oam_hook.py: `str r1,[r4,#4]` and
`pop {r0-r4,pc}` (`1fbd`) on both paths; the miss path's `ldr r0-r3` before the bl is KEPT
(it restores the site's regs before the RSG chain; redundant with the pop, harmless -
decision stated in the tsv header). tests/test_ring_oam_hook.py gained
test_epilogue_returns_through_the_saved_lr and the hit-store offset was re-pinned to #4.

Fixed blob disasm (patches/ring_oam_hook.tsv row 468736, 138 bytes + 36-byte table):

```
0x08072700: 1fb5     push {r0, r1, r2, r3, r4, lr}
0x08072702: 45f6d870 movw r0, #0x5fd8
0x08072706: c0f20020 movt r0, #0x200
0x0807270a: 221a     subs r2, r4, r0
0x0807270c: d208     lsrs r2, r2, #3
0x0807270e: 072a     cmp r2, #7
0x08072710: 22d8     bhi 0x8072758
0x08072712: 47f65e50 movw r0, #0x7d5e
0x08072716: c0f20020 movt r0, #0x200
0x0807271a: 0088     ldrh r0, [r0]
0x0807271c: 0428     cmp r0, #4
0x0807271e: 1bd0     beq 0x8072758
0x08072720: 04f10401 add.w r1, r4, #4
0x08072724: 0888     ldrh r0, [r1]
0x08072726: 42f26671 movw r1, #0x2766
0x0807272a: c0f60701 movt r1, #0x807
0x0807272e: 0a88     ldrh r2, [r1]
0x08072730: 4b88     ldrh r3, [r1, #2]
0x08072732: b0eb0200 subs.w r0, r0, r2
0x08072736: 9842     cmp r0, r3
0x08072738: 00d2     bhs 0x807273c
0x0807273a: 08e0     b 0x807274e
0x0807273c: 01f10401 add.w r1, r1, #4
0x08072740: 42f28a72 movw r2, #0x278a
0x08072744: c0f60702 movt r2, #0x807
0x08072748: 9142     cmp r1, r2
0x0807274a: f0d3     blo 0x807272e
0x0807274c: 04e0     b 0x8072758
0x0807274e: 0098     ldr r0, [sp]
0x08072750: 0199     ldr r1, [sp, #4]
0x08072752: 2060     str r0, [r4]
0x08072754: 6160     str r1, [r4, #4]
0x08072756: 1fbd     pop {r0, r1, r2, r3, r4, pc}
0x08072758: 0098     ldr r0, [sp]
0x0807275a: 0199     ldr r1, [sp, #4]
0x0807275c: 029a     ldr r2, [sp, #8]
0x0807275e: 039b     ldr r3, [sp, #0xc]
0x08072760: 00f016f8 bl 0x8072790
0x08072764: 1fbd     pop {r0, r1, r2, r3, r4, pc}
```

## Status at budget cutoff (2026-12-16, ~req 200): gate landed, per-slot repaints NOT yet landed

Landed and green:
- `patches/ring_oam_hook.tsv` + `work/gfx/p179/build_ring_oam_hook.py`: scene-guarded OAM
  gate at 0x08072700, hit path restores the site's two stores, miss chains to the sibling
  beg pin at 0x08072674; proof stub is now `b 0x08072674` (was `bl`, which returned into
  the zero pad and blacked every route frame).
- `tests/test_ring_oam_hook.py`: 7 tests green, incl. `test_proof_stub_tail_jumps_to_sibling_and_stays_out_of_tsv`
  (synthetic 16 MB ROM via the builder's `--proof-stub`; asserts mnemonic `b`, target =
  sibling, pad stays zero, stub never enters the stage TSV).
- Proof shots on `work/gfx/p179/scratch_chip.gba` (fixed stub + chip rows in place):
  `work/gfx/p179/rt_chip/*`; beg frame OAM slots 12-15 read back `(99,59) (99,27) (94,2)
  (58,0)` - byte-identical to the pre-gate dump, so the gate chain preserves the sibling
  pin on the beginner page.

What the pixel diff then proved (work/gfx/p179/diff_chip.py, EN pre-fix frames from
`work/gfx/p179/dumps/scratch_gba_*`):
- mt f021900, fp f013850, mp f007970, hv f022260: **0 px differ** pre vs post, and OAM
  dumps are byte-identical pre vs post on all four screens. The garble is NOT an OAM
  artifact and the chip-row repaints (`gfx_matchlabels.tsv` row @5174180,
  `gfx_begpage.tsv` row @5149748 - one nibble each vs HEAD) do not feed these screens.
- JP-vs-EN frames (`work/gfx/p179/mt_jp_en_full.png`) show the real mechanism on the tab
  bar: JP draws one kanji per tab cell (パ 終 投 / 中 待 初); EN draws **blank cells plus
  one cell with two overlapping crushed strings** - i.e. the EN label tilemap rows are
  wrong/missing and a stale label row overlaps, a tilemap/tile-source defect, not object
  placement. Same family as the other fails: missing or double-drawn label rows
  (match_tabs 4th slot, freeplay 4th tab + stack next to GIVE UP, ms/kv runs above BOARD,
  mp run under the A slot, beg GAME SETUP / WARNING, freeplay_panel GAME header).
- ms f011200 / beg f013400 diffs are real but land outside my guessed slot boxes
  (ms bbox (156,145)-(203,153); beg (209,100)-(237,115)): the boxes in `diff_chip.py`
  need remeasuring from the crops, not from the verdict prose.

Next lever (not started, budget): causal sweep per garble box with `tools/patchdiff.py
--patch` / `tools/mgba_sweep.py` zero-fill to find the ROM window feeding the missing /
double-drawn label glyphs (candidates: the tab-bar tilemap rows, the canvas pool
0x3AA780-0x3AC3FF family, the shared font 0x6D000-0x718FF), then stage the corrected
rows. Until that lands, all seven listed slots still render garbled on scratch; the
acceptance bar (single clean English label per slot) is NOT met and no commit is due.
