## Pass 41 (2026-11-24): the rank-up banner wall is an unidentified SRAM rank field

- `gfx.rankup.left` (0x4FFF04) / `gfx.rankup.right` (0x4FFB04) are **still unverified on screen** -
  not a paint defect, the event never fires. Detector that works: `tools/vramtilewatch.py --sig
  0x4FFF04:0x800 --tiles 4` over the new win route `tools/routes/rankup.txt` (9 handicap + row-1
  wall -> the beginner AI resigns; kifu card proved `14 moves / B +Res`): 60410 frames, **0 hits**
  for both blocks. `mgba_run.py --find` is blind here (chunky ROM -> planar VRAM conversion).
- The banner is a rank-up *event*: fresh save = Rank 1 star / `0W 0L 0D`; the scripted resignation
  wins change only SRAM checksum `0x0105` and flag `0x0288`; a counted draw prints `SCORE:760` and
  the only EWRAM u16 tracking it (`0x0200003E`) is display scratch - poking 30000 into it at
  f300/f15000/f24200 never moves the printed number. `760` is nowhere in the 32 KB SRAM save.
- Still unmapped: the win/rank counter field, and the chain that banks a result (post-game kifu card
  -> `終了`: DOWN,DOWN from the kifu NEXT arrow reaches `棋譜保存`/`終了` at f31600/f32500, but `A`
  there did not close the panel, so no second match and no accumulated wins).
- New probe flags in `tools/mgba_run.py` (reusable, documented): `--poke FRAME:ADDR:VAL`,
  `--findram FRAME:VAL`, `--ramdump FRAME:REGION=out.bin`, `--sav FILE` (SRAM in/out across cold
  runs; it writes SRAM back unconditionally at run end - never point it at a real save).
  shortcut: the rank field is still unknown, so the pokes could not force the banner; upgrade path is
  the decompression call site for `0x4FFF04` (see `docs/re/graphics.md` §Rank-up banner).
- Shots: `work/gfx/p40/{w1,p1,p2,p3,ram1,det,rec1,g9,g10}/`.

