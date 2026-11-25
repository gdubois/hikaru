## Pass 59 link-atlas classification (2026-11-25): the last two open rows resolve

Read-only worker `AtlasRE` — analysis only; every number it cites was already committed. Rows:
`gfx.linkname.plate` -> `out-of-scope` `0x093304+0x80`; `gfx.linkmsg` -> `dead`
`0x3C2FC4+0x30,0x3C4254+0x160`; new row `gfx.linkmsg.atlas` -> `open`
`0x3C2FA4+0x20,0x3C43B4+0x44C`. Doc: `docs/re/multiplayer.md` §Atlas RE.

- The `0x3C2000`-`0x3C4B00` band is a chain of HG type-04 records and the arithmetic closes: the
  dialog record's header is `0x3C2FC4` (N=74, bpp=4) so its payload is `0x3C2FD4`-`0x3C4254`,
  which is exactly where the shipped stage (`0x3C2FF4+0x1260`) ends. Its first payload tile
  (`0x3C2FD4+0x20`) is the plate fill — 27185 px over all 480 cells — and carries no kana, which
  is why it sits outside the stage. `0x3C4254`-`0x3C4414` is fourteen windows at 0 px each.
- The catalog is a glyph set, not a canvas: 42 of the dialog's tiles are byte-identical to the
  options-screen label glyphs and 28 to another label set, which is why a row-major render reads
  as noise. The codec was solved all along (`tools/atlas_codec.py`, `tests/test_atlas_codec.py`).
- Two row statements were wrong and are corrected in place: the dialog atlas is **BG char VRAM
  `0x08000`-`0x09300`**, not "VRAM 0x80EC as OBJ indices 1031+" (OBJ 1D mapping cannot address
  `0x80EC`, and the dialog text is absent from the OBJ render); and the plate row's "sweep
  `0x93300-0x93420` changes 0 px" was the dialog's sentence mis-copied onto it — the committed
  sweep moves 112/128/128 px exactly inside the name box.
- The plate's kana is **engine text**: one 16x16 glyph (`0x093304+0x80` == OBJ VRAM
  `0x12000`-`0x1207F` verbatim) drawn at two x positions, with OBJ slot `0x12080` having no ROM
  source at all. The name is player data (no row in `text/script.tsv`, cf.
  `gfx.hud.namelabel`), so painting the bank would corrupt names everywhere.

