## Pass 163 (2026-12-14) - the 8-char name overflows the in-match panel name row and the record Name/Rank row caps at two glyphs - both display-side, full name present in DFF8

Slice owner: Name8End. Read-only QA on the committed build `de313304490c37794b708a7cfa2432fd88676410`
(pass-160 reorder hook). Rich-save fixture `work/qa/p154/save8_proof.sav` (name field at SRAM 0x2A0 =
`41 42 43 44 45 46 47 48 00`, provenance pass 154/160), copied per run to `work/qa/p163/fix8_*.sav`.
All shots and zooms under `work/qa/p163/`.

## Per-surface results, 8-char ASCII name `ABCDEFGH`

| # | Surface | Route / frame | Verdict |
|---|---------|---------------|---------|
| 1 | In-match right panel, player row | `r_match2.txt` f19500 | **OVERFLOW/CLIPPED**: 8 px pitch from x195, A-E complete, F clipped mid-glyph at the screen edge (x239), G/H off-screen; 64 px run vs ~40 px field (x195 to panel inner edge ~x234) |
| 2 | Record screen Name/Rank row | `r_rec_panel.txt` f7500 | **2-glyph display cap**: exactly 2 glyphs for every save name; field gap x44-116 = 73 px >= 64 px, so 8 chars would fit pixel-wise if drawn |
| 3 | Kifu card name row | 4 save-present variants f31000-47000 | **NOT-REACHABLE** with a seeded save: the route body desyncs at opponent-select/match-start timing (the route's own header warns of this); the card screen never appears |
| 4 | 5-cell Name/Rank row | same physical row as #2 | hub and match-setup carry no name row; GAMES/DETAILS subpages inert with a seeded save |
| 5 | Salon/dialog mentions | `r_match2.txt` f6500-9400 | name never surfaces (fixed `Ishikawa "Welcome."`; opponent card shows opponent only) |

## Surface 1 detail (the only pixel overflow)
Glyph boxes: A 195-202, B 203-210, C 211-218, D 219-226, E 227-234 complete; F 235-242 clipped at
x239 (5 of 8 px visible); G 243-250 and H 251-258 entirely off-screen. Zooms:
`zoom_match2_f19500_playerrow_12x.png`, `zoom_match2_f19500_panel.png`. Before 8-char names existed the
row held 4 chars = 32 px and fit; enabling the capacity turned this row into a regression surface of the
feature. Fix family = ruling 39 / pass 100: the row width lives in the wram row table rebuilt per-frame;
no ROM byte carries the clip or a scale flag; the minimal trampoline on the printer path `0x285BE` was
falsified there (blacked out the name-entry screen).

## Surface 2 detail (2-glyph cap, 2nd glyph unexplained)
`ABCDEFGH`->`AB`, `AAAAAAAA`->`AA`, `WXYZ`->`WA`, `Akira Touya`->`AK`, 4-kana->`ああ`: the second glyph
is not always source char 1, so the cap is not a simple slice. Display-side, not seed-side: WRAM dump at
f7500 shows `0x0200DFF8` = `"Name ABCDEFGH\0\0/Rank\0..."` (full name present) while `0x0200B154` is
zero. Zooms: `zoom_recpanel_f7500_namerow.png`, `zoom_namerow_fixtures.png`, `zoom_recpanel_f8000_namerow.png`.

## Dead ends
- Fresh-hub key steps (`120 down/200 right/20 a`) must be skipped on save-present hub entry (the glove
  enters elsewhere); first match/kifu attempts landed on hub frames (`work/qa/p163/match/`, `kifu/`).
- GAMES and DETAILS panel buttons ignore A with a seeded save.
- The kifu summary card needs a save-present route variant that does not exist yet.

## Consequence
Surfaces 1 and 2 are the same row-field family and both need the row builders traced before any widening:
RowFields (165) dispatched with the measurements above as given facts. Until it lands, an 8-char name
clips mid-glyph at the in-match panel edge and the record row shows two glyphs - document as a known
limit, not a shipped defect fix.
