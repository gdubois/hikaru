## Shot audit (2026-11-25): the catalogue is complete against every screen we can route

Read-only worker `ShotAudit` (13 min) reading all 19 EN battery shots for Japanese no row
accounts for, and for paint-quality damage. Nothing was painted; index +3 rows/1 box fix
(`bbeca2b7b6`).

- **No unpainted drawn Japanese anywhere.** Every readable string in every EN shot maps to a row
  with status painted/shipped, or to a deliberate keep. The only Japanese still on screen is the
  *player's own* kana name (typed on the kept keypad, shown on seven screens) and the 3-4 px
  monitor pseudo-glyphs.
- Two accepted keeps existed only as prose (pass-18 status log, `docs/re/chrome.md` §Label 3a/3b),
  so they got rows: `gfx.hub.mangacover` (kept-jp — red display-style lettering on the desk manga
  cover, (77,100)-(120,140), 8bpp container `0x5C5640+0x5D340`, glyphs ≤5 px so nothing is
  transcribable) and `gfx.hub.wallpicture` (nothing — the framed brush scribble has no
  letterforms).
- `gfx.title.brushkanji` box widened to (14,8)-(82,128): the brush ink reaches x82/y128 in
  `title_en.png`, ~20 px past the old box. Still kept-jp under ruling 8.
- Flags logged, none a regression: the name-entry marquee's EN tail (`… PRESS THE OK BUTTON`) runs
  past the screen edge — the JP strip overflows identically, so it needs a scroll check, not a
  paint; a lone engine `i` at ≈(224,28) on the in-match right panel where JP shows 「り」; the
  16×32 `NONE` value cell reads as a barcode at 1× (legibility, not ink); options underlines strike
  the bottoms of the capitals (byte-identical JP art, accepted pass 18).
- Caveat on its numbers: `ShotAudit` had no shell, so its px-diff table came from
  `work/qa/battery47.log` (pre-panel build) and two screens had no logged number. The authoritative
  numbers are the 19-screen run above.
- Catalogue after this: 83 rows — 62 painted, 6 shipped, 5 kept-jp, 3 out-of-scope, 3 dead, 3
  nothing, **1 open** (`gfx.linkmsg.atlas`).

