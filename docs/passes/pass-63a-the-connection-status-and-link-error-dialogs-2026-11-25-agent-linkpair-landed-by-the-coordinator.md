## Pass 63a the connection-status and link-error dialogs (2026-11-25, agent `LinkPair`, landed by the coordinator)
- The other four reachable records: `0x3C66C4` CONNECTED AS 1P. / DO NOT UNPLUG THE CABLE / UNTIL THE LINK
  ENDS., `0x3C7794` the same with AS 2P., `0x3C88A4` LINK ENDED., and `0x3C9074` COMMUNICATION ERROR
  OCCURRED / CHECK THAT THE CABLE IS / CONNECTED CORRECTLY. (red palette `0x3252B0`).
- **What a 1-line dialog's live box actually is:** the kana sit at screen y 62..81 as pass 62 guessed, but
  the DMA'd slices cover **four** cell rows (y 56..87) x 16 columns (x 56..183) - a 1-line box is not one
  row. No 2-line record has been measured live yet, so `y=14..49` is still unconfirmed.
- `roles()` cannot resolve ink/outline from the red record's own frame (its halo nibble is `(248,48,48)`,
  not blue) and paints nothing; the roles base is the same forced frame shot with entry 7's palette pointer
  swapped to blue (`work/gfx/p63a/poke7blue.tsv`) - committed as `docs/re/graphics/link_error_blue_forced.png`.
- Copy matched to shipped v0.3, not to the pass-62 proposal: `text/untranslated.tsv` 0x684b0/0x684c0 already
  say "Communication error occurred". Line 1 of the error dialog is set at x=40 without its final period -
  cell (32,48)'s JP tile carries only the palest halo ramp (8 px usable), so a leading `C` at x=32 would
  lose its left stroke. The 1P/2P pair is lettered together (JP extents agree to the pixel) but needs two
  tile maps: index-aligned only 109/134 slots match and 2p has one extra window at cell (136,80).
- Landed as one stage `patches/gfx_linkconn.tsv` (405 rows, disjoint payloads) with maps
  `patches/gfx_link{1p,2p,ended,error}_cells.txt`; proof pairs cut from **build** shots
  (`work/gfx/en_b4..b7_gba_f007970.png`) against the worker's JP controls; report
  `docs/re/link-records-63a.md`; index rows `gfx.linkmsg.{1p,2p,ended,error}` -> `painted`.
- Coordinator checks before landing: re-applied the stage to the worker's `text.gba` and the paint chain
  reproduced byte-identically; all 11 link records now re-paint from committed inputs inside
  `tests/test_gfx_linkmsg.py`; the four new dialogs read clean on the shipped build (the pairs above).
- Promoted `work/gfx/p63a/applypoke.py` to `tools/applypoke.py` (passes 61/63 all drive it; the build
  proof shots above are poked build copies).