## Pass 54 rank hunt (2026-11-25): the SRAM field map, and the banner's spawn site

Worker `RankGate`, measurement only, scratch ROM `work/gfx/p54/scratch.gba`, route
`tools/routes/win9_record.txt` (win by resignation at f=30753). New probes: `tools/ramwp.py`
(watchpoints, `--poke`/`--poke-each`/`--dump`, prints PC/LR/GPRs + disassembly), `tools/rambp.py`
(breakpoints, `--ramdump`), `tools/ramwatch.py` (per-frame value log), `tools/rankprobe.py`,
`tools/routes/rank_probe.txt`. Full write-up: `docs/re/graphics.md` §Rank-up banner, subsection
"Pass 54: the field map, and where the banner actually lives".

- Save directory under `ABBACKUP`: SRAM `0x000C`+ = 4-byte entries `[in-use, table, first-block,
  block-count]`; table 0 = block 4 (`0x0200`, settings), table 1 = block 5 (`0x0280`, 0x27 blocks,
  records), table 2 = block `0x2C` (`0x1600`). ROM `0x04F8(table,index,size,dest)` resolves
  `0x0E000000 + (block<<7) + index` through the validating reader `0x05F090`.
- **Player record = SRAM `0x0280`, 0x2c bytes**, fetched by `bl 0x19234(0xff, buf)`: `+0x0c` u16 wins
  (proved 0->1 at the win), `+0x0e` losses, `+0x10` draws, `+0x01` u8 -> result-script var5 (RAM
  `0x0200D1DA`), `+0x04..07` stamp `28 48 FB 32`. **There is no points field** - stars are a function of
  W/L only, so pass 50's "rank points at `0x0121`" is a checksum-table byte and no promo `.sav` can seed a
  rank.
- W/L/D decided by `bl 0x19C64` (margin vs a 3-entry threshold table, entry by handicap `9->0`, `13->1`,
  else 2), applied by `0x19C04` to both player structs (IWRAM `0x03007C34`/`0x03007C44`); SRAM rewritten by
  the byte loop `0x28DDA`-`0x28DE6` (caller `0x28EFD`). Result-scene script vars are halfwords at struct
  `+0x208` (`0x0200D1D0`…), written by `0x22CC8`; post-win var2=7, var4=1, var5=record`+0x01`, var9=9,
  var10=1.
- Claimed (and corrected by pass 55, below): that `0x321E00`+ is the result-card scene's object table with
  0x14-byte records `(objDef, art-END, blob, …)` and that record `0x321E14` names the banner art
  (`0x08500704` = `0x4FFF04+0x800`), with objects spawned by `bl 0x283A8(0x60, idx)` and the result script
  issuing idx `0,1,3,4` only. The art field is a **START** pointer, not an END; `0x321E14` is the
  rank-**DOWN** bubble; and the spawn op is script opcode `20 <record-addr>` + `22 <y<<16|x>`, so the
  `movs r1,#4` -> `#2` lever was a dead end. Worth keeping: the table exists, its records name art blocks,
  and no save field in the win9 flow gates the rank-change art.
- Negatives: 0 read-watchpoint hits on `0x084FFB04:0xC00:0x200` (f=30000-32400); pinning SRAM `0x0281`=1
  every frame (var5 confirmed 1 at f=31560) loads nothing; `0x0200B060` (`+4` = 2 vs the handler's `==3`,
  `+0xc` = 1 -> table `0x067874` = opponents, not a ladder) is untouched at match end.
- Gotcha: watchpoint ranges are 24-bit, so IWRAM `0x03007C2C` must be watched as `007C2C`, not `7C2C`
  (recorded in `docs/skill-gotchas.md`).

