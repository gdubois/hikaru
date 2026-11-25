## Pass 56 rank-down bubble (2026-11-25): lettered, on screen behind the poke

Worker `BannerDown` (19 min), scratch ROM only - no `build.py`, no battery. Stage `patches/gfx_rankdown.tsv`
(header + 2 rows) wired at `build.py:47`; tool `tools/gfx_rankdown.py`; test `tests/test_gfx_rankdown.py`;
index row `gfx.rankdown.bubble` = painted `0x500704:0xC20`.

- The record's art pointer `0x500704` is an **`HG` container header** (magic `48 47`, `0x20` bytes), not tile 0
  - the same shape as the up-block, whose pointer `0x084FFAE4` is also its header (which is why
  `patches/gfx_rankup.tsv` starts at `0x4FFB04`). The 96 canvas tiles follow in cap-then-left order: cap
  `0x500724+0x400` (32x64), left part `0x500B24+0x800` (64x64). Header and the 62 non-kana tiles untouched.
- Decode confirmed by reading the kana cleanly: chunky 4bpp, row-major 8x8, low nibble = left pixel. Canvas
  96x64, ink bands at rows 12-23 and 26-38 - five rows lower than the up-bubble, tail hanging on the other side.
  Body index 15, outline+tail gradient 5-14, kana ink 1-4.
- Paint: `YOUR RANK` rows 14-20, `WENT DOWN` rows 29-35, x 21-69 centred on x=45, ink in the kana's own stroke
  index (index-preserving). 485 bytes changed across 34 of 96 tiles; the EN canvas holds exactly 265 index 1-4
  pixels, all drawn letters (per-tile assert, "exactly 34 tiles changed"). `gfx_stagescan.py diff` = 157 runs /
  485 B inside the declared rows; `overlaps` 773 rows, 0 collisions.
- On screen: `work/gfx/p56/en/scratch_gba_f031900.png` vs JP control `work/gfx/p56/jp/scratch_jp_gba_f031900.png`,
  pair `work/gfx/p56/bubble_pair.png`; poke `0x32212C: 08322154 -> 083221E4` lives in `work/gfx/p56/poke.tsv`
  and ships nowhere. First look at this palette: cream body, purple outline, near-black ink - index 1 is right.
- Unintegrated: no build, battery, smoke or BPS covers these bytes yet, and no shipped route reaches the gate,
  so the real-build look still depends on the mode-6/SRAM door (queue (b)).

