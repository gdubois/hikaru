## Pass 55 rank hunt (2026-11-25): the banner renders, the map was backwards, and rank-DOWN is still JP

Worker `BannerPoke` (27 min), scratch ROMs under `work/gfx/p55/` only - `build/` untouched (sha1 still
`e7824c6c…`). New tools: `tools/vramromscan.py` (index every 32-byte tile in a VRAM dump, then walk the
whole ROM: raw hits = DMA'd verbatim, converted hits = chunky->planar), `tools/blsites.py` (every `bl` to an
address plus the instructions before it), `tools/vramtilewatch.py --poke-each FROM:ADDR:VAL[:W]`. Write-up:
`docs/re/graphics.md` §Rank-up banner, "Pass 55: it does render - and here is the gate".

- **Detector artifact, not absence**: this art reaches VRAM verbatim (949 raw whole-ROM tile matches at
  f=31900 of `win9_record`, 0 converted), so `vramtilewatch.py --sig` - which searched a handful of
  signature tiles for a chunky->planar convert - could never have seen it. That retracts the "0 hits in
  43050 frames" reading from passes 41/53/54.
- Object records at `0x321E00` (art field = **START** pointer): `0x321E00` -> `0x4FFAE4`-`0x500704` =
  `ランクが上がりました` rank-**UP** bubble - the block `patches/gfx_rankup.tsv` repaints; `0x321E14` ->
  `0x500704`-`0x501324` = `ランクが下がりました` rank-**DOWN** bubble, **still JP in the shipped build**;
  `0x321E50`/`0x321E64` -> `0x501EF4`-`0x5029E4` = the post-game score card, the only one the win route
  loads. Only pointers in the ROM: `0x084FFAE4`@`0x321E04`, `0x08500704`@`0x321E18`.
- Scratch pokes (never shipped): `scratch2.gba` `0x32212C: 08322154 -> 083221E4` renders rank-DOWN;
  `scratch3.gba`/`scratch3_jp.gba` `0x32212C: 08322154 -> 083221CC` renders rank-**UP in English: "YOUR RANK
  / WENT UP"**, legible and in-bounds -> **the shipped repaint is correct, ship as-is**. Failed pokes:
  `0x3221B8: 02 -> 00` (no effect, the bubble state `0x083221A0` is never entered), `0xE514: 29 5e -> 02 20`
  (worse: `var3==2` hits the first FC switch and parks the script).
- **The gate**: `bl 0xE440` (4 sites) writes `mode -> [0x02008780+8]`, `val -> [0x02008780+0xa]`; the
  post-game caller `0xA466` sets mode 7/8/9 from the sign of `[0x0200002A]` and `val` from `[0x02000023]`
  (1 = up, 2 = down, else 0). Win9 writes `mode=7, val=0` at f=31438 and `[0x02000023]` has **no writer in
  43050 frames**. The other caller `0xA250`-`0xA260` passes `val = SRAM player-record byte +0x01` (SRAM
  `0x0281`) with `mode=6` -> script `0x08321220`: that is the only **save-fed** door to this art, and the
  next lever for a look without a code poke (seed `0x0281=2` with `tools/mgba_sav.py`, load with `--sav`).
- Not checked: who writes `[0x02000023]`; the mode-6/`0x08321220` path; the codec question from pass 44
  (the blocks match VRAM raw yet read under a chunky decode - presence was measured, not codec).

