## Pass 61 integrated (coordinator, 2026-11-25)
- Worker `LinkFail` proved the trigger, measured the boxes and painted both sibling records on a scratch
  ROM; the coordinator landed it: `patches/gfx_linkmsg.tsv` (185 rows, 4419 B) in `GFX_STAGES`, the cell
  maps committed as `patches/gfx_linkfail_cells.txt` / `patches/gfx_linkwait_cells.txt`, and
  `tests/test_gfx_linkmsg.py` re-running the painter to demand this build byte-exactly (commit `ecd33fb2e4`).
- The integration bug worth remembering: **the label record cannot reuse the shipped dialog as its colour
  roles base.** Its cells sit over different plate colours in that frame, so `roles()` assigns ink and
  outline to the other indices and every painted byte differs, even though both frames use nibble 15 for
  fill and 1 for the halo. Committed fix: `docs/re/graphics/link_label_forced.png` (entry 1 forced at
  f7970) is the label pass's `--base`.
- Proof on the **shipped** build rather than a scratch ROM: `work/gfx/p61/poke.tsv` / `poke2.tsv` applied to
  `build/Hikaru no Go (English).gba` give `work/qa/mgba/verify_fail_gba_f007970.png` (red
  `LINK FAILED. / CHECK THAT THE CABLE IS / CONNECTED CORRECTLY.`) and `verify_label_gba_f007970.png`
  (blue `CONNECTING...`); JP control `work/gfx/p61/jp_*_gba_f007970.png`, crops
  `docs/re/graphics/link_fail_pair.png`, `docs/re/graphics/link_label_pair.png`.
- Index: `gfx.linkmsg` re-scoped to the live-but-inkless bytes (`nothing`), `gfx.linkmsg.atlas` `painted`
  with ranges `0x3C2FA4+0x20,0x3C4264+0x4C0,0x3C4734+0x1300`.
- Battery 19 screens byte-for-byte the same numbers as the pass-56+58 run, smoke ok,
  `dist/hikago_en_gfx_29a72059.bps` 203519 B self-verified (base crc32 `5A6C7537` -> result `04DE8BDD`).

