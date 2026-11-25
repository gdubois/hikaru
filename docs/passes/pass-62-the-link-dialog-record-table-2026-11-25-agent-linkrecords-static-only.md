## Pass 62 the link-dialog record table (2026-11-25, agent `LinkRecords`, static only)
- The table at `0x2CF250` is 13 x 16-byte entries `{map ptr, HG-04 record ptr, HG-03 palette ptr, 0}`; the
  13 record payloads are exactly the pass-59 chain `0x3C2FC4`-`0x3CEC54` (`hdr[n+1] == hdr[n]+16+blocks*64`,
  pinned by a test). The entry at `0x2CF320` has the same shape but HG-02/HG-05/HG-03 containers - the
  OBJ plate-label dialog family of passes 23/59 - and is not walked.
- Placement rule: map entry `0xF000|tile`, tile `t` -> the 32-byte chunky 4bpp tile at `payload+32*t`; map
  cell `(col,row)` -> screen `(24+8c, 40+8r)`. For the shipped record that reproduces all 147 measured live
  cells of `patches/gfx_link_cells.txt` and nothing else.
- A payload is one pre-rasterised sentence stored row-major (24 slices wide), **not** a kerned glyph set: EN
  must be re-rendered whole, and two records sharing a sentence have only 10 byte-identical tiles. Ink block
  inside the 64-px map area: `y=7-57` for 3 lines, `14-49` for 2, `22-42` for 1 - so the 1- and 2-line
  dialogs use shorter boxes than the measured 3-line `(32,40)-(208,104)`.
- All 13 compose to legible kana; transcriptions and proposed English in `docs/re/link-records.md` (also
  `work/gfx/p62/rows.tsv`, 13 renders `work/gfx/p62/record_*.png` and crops `work/gfx/p62/lines/`). The two
  error records take the red palette `0x3252B0`, the other 11 take `0x325280`.
- New promoted tool `tools/hgmap.py` (`--list` / `--all` / `--crop` / `--scale` / `--lo` / `--hi`) with
  `tests/test_hgmap.py` (table extent + pairing + chain, placements == measured cells, codec round-trip).
- Registered: 9 rows `open`, `gfx.linkmsg.friend` (`0x3C5A34`) `dead` by judgement - `友達`/`登録` appear
  nowhere else in the index or any route and this title links by cable only, which is not proof.
- Open risks from that pass: no emulator was run, so every screen guess is from the copy plus the
  pass-59/60 measurements, and the on-screen boxes of the 1- and 2-line records are unmeasured. The
  `初めから` menu label named inside `0x3CB864`'s copy is not in this table.

