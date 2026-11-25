## 2026-11-22 (pass 9, main session) — name-entry screen: blocked, documented
- Added route `tools/routes/name_entry.txt` (title -> name-entry keyboard screen, shot at
  f6300) and ran the zeroing sweep over `0x3C0000-0x3E0000` and `0x4DC000-0x4F0000`
  (`work/qa/am_name{,2}.tsv`).
- Result: this screen's chrome is NOT paintable in place — its kana glyphs are shared
  between the instruction line and the keyboard grid (de-duplicated atlas: 28 of 350
  zero-boxes pin to one cell, the rest are unions), and the art region is inside a
  compressed HG container (no LZ77 header covers it; chunky render is noise; per-block
  entropy 9.97 bits). Details and the two entry routes in `docs/re/graphics.md`
  §Name-entry screen.
- The keyboard itself already has an alphanumeric tab (英数字) and 決定, so entering
  English names is not blocked by the engine — only the labels are unreadable.
- Tooling fixes committed: `tools/p6_probe.py` pins its own route (env `P6_ROUTE` instead
  of inheriting, unique scratch-ROM path so parallel runs cannot corrupt each other,
  `--frames` so `--shot` exists past the route end), `tools/p6_bgmap.py` skips the
  ambiguous `-` rows, `tools/mgba_run.py` ignores `#` comments in route files.
- No ROM or patch changes this pass; build unchanged (`e540868bd87b01746d7d370eb1b8baa702e5483a`).
- Next: crack the HG type-03 container codec (align a VRAM dump against the container) —
  it gates the name-entry chrome and the archive/story label bitmaps at `0x3225C0-0x325xxx`.

