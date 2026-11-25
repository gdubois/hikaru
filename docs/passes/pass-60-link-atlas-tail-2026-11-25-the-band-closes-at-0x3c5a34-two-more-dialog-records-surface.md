## Pass 60 link-atlas tail (2026-11-25): the band closes at `0x3C5A34`, two more dialog records surface

Worker `AtlasTail` (15 min), `tools/tilecells.py` cold boots at f7970 on route
`multiplayer.txt`, nothing painted. Table `work/gfx/p60/cells_tail.tsv` (180 rows), composite
renders `work/gfx/p60/map_*.png`. Doc: `docs/re/multiplayer.md` §Atlas RE, *Tail sweep*. Index:
`gfx.linkmsg.atlas` stays `open`, ranges now `0x3C2FA4+0x20,0x3C43B4+0x1680`.

- 181 windows of `0x20` filled one at a time (`0x3C43E4`-`0x3C5A44` on the record-tile grid plus
  the inter-record gap `0x3C2FA4`): **every one moves 0 px**; controls re-run first agree with
  `patches/gfx_link_cells.txt:148-150` (`0x3C4234` 58 px @ (48,88); `0x3C4254`/`0x3C4274` 0 px).
  Contiguous with the committed `0x3C43B4/D4/F4` rows, so all of `0x3C43B4`-`0x3C5A34` sits inside
  measured 0-px windows. The `0x20` granularity is right for these records: `0x3C4724`'s tiles sit
  on a `0x14` grid and straddle two windows each, both 0 px.
- The real boundary is the *next* header: `tools/hg04.py --lo 0x3C0000 --hi 0x3C5000` gives the
  chain `0x3C09A4` → pay `0x3C09B4-0x3C1E34`, `0x3C1E34` → `0x3C1E44-0x3C2FC4`, `0x3C2FC4` →
  `0x3C2FD4-0x3C4254` (the shipped dialog), `0x3C4254` → `0x3C4264-0x3C4724` (19 blocks),
  `0x3C4724` → `0x3C4734-0x3C5A34` (76 blocks), next header `0x3C5A34`.
- New structure: those four headers are entries of a **16-byte record table at `0x2CF250`**
  (field 1 = header pointer; later entries `0x3C66C4`, `0x3C7794`, `0x3C88A4`), each paired with an
  `HG4848` 24x8 BG map — `0x33DB6C`, `0x33DCFC`, `0x33DE8C` (entries `F0|tile`, stride `0x190`).
- Compositing each record's chunky tiles through its own map (control `work/gfx/p60/map_2FC4.png`
  renders the shipped dialog line cleanly) reads record `0x3C4724` as **通信に失敗しました** plus a
  second line, and `0x3C4254` as a short label line. So the tail is not `gfx.match.deadtwins`
  plumbing — it is the **link-failure dialog**, sole copy: only 14 of 95 payload tiles have any
  byte-identical twin, and `0x3C3014` paints 64 px while its copy `0x3C4774` paints 0.
- Verdict `open`, not `dead`: 0 px only proves "not DMA'd while the STARTING LINK PLAY dialog is
  up", and the atlas is in none of the 17 VRAM dumps the repo holds. Plan in the row notes = the
  151 tiles map `0x33DE8C` places (`0x3C4754-0x3C5A14`) plus the 37 map `0x33DCFC` places
  (`0x3C4284-0x3C4704`), shipped `gfx_link_dialog` colour roles (BG bank 0, index-0 frame, white
  ink, dark-blue outline), map-derived boxes (40,40)-(216,104) and (88,56)-(168,88) calibrated on
  the measured live cells. Gap `0x3C2FA4` = all-zero padding, nothing there.

