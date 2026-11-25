## Pass 18 (2026-11-23): QA battery fixed to shoot real screens; visual QA over it
- `tools/qa_shots.py` was shooting the *total frame count* of each route plan, which lands
  on the wrong screen: `main` f6335 and `name_entry` f6375 are both the name-entry screen,
  and `modes`/`archive`/`hub` were all the desk room - so its `SAME` verdicts proved
  nothing. It now iterates `qa_tour.SCREENS` (`from qa_tour import tour`) and shoots each
  screen's last documented frame; CLI args filter by screen name. `qa_tour.SCREENS["hub"]`
  frames 4500/6000 -> 8300/10000 (4500/6000 is still name entry; `hub_desk.txt`'s last A is
  at f8060).
- Battery on base JP vs build (`work/qa/shots/<screen>_{jp,en}.png`):
  title SAME (logo kept JP) / modes SAME (desk) / hub SAME (desk, glove on phone) /
  name_entry DIFF 821 / options DIFF 2457 / freeplay DIFF 1221 / match_tabs DIFF 2231 /
  archive SAME. Archive `SAME` is a **route gap, not a lost patch**: `archive.txt` never
  opens the CRT panel (f7380/f7450/f8300/f9500 all show the desktop, JP-vs-EN 0 px), while
  the shipped label blocks do differ in the built ROM (0x4FEC74 52/64 B, 0x4FED74 41,
  0x4FF6B4 30, 0x4FF7B4 29, 0x4FF8CC 51, 0x4FF9E4 50 changed bytes vs base JP).
- Text gate: `jp_left.py --sjis --gba-ptrs` on the build = **0 reachable JP runs**.
  `textcover.py` (release-ships-unseen-text gate) is N/A here: no TEXT-address hook exists
  in this harness, and the drawn-text equivalent is `qa_shots.py` + the shot read.
- Visual QA over the eight pairs (crops `work/qa/shots/qa18/`, `qa20/`):
  - options: RENAME (61,17)-(127,29), ERASE DATA (81,53)-(203,65), END (60,89)-(86,101) all
    legible, no clipping; the cyan underline crosses the capitals' bottom row, ink on top.
    Glossary gap found and filled: 名前変更→RENAME, バックアップ初期化→ERASE DATA rows.
  - name_entry: HIRA/GANA, KATA/KANA, A-Z/0-9, OK correct and glossary-exact; the kana keypad
    is Japanese by design (HIRAGANA mode) - accepted. Open bug stays the prompt marquee.
  - freeplay: tabs read PASS / END GAME / GIVE UP / PA·USE / UN·DO / SET UP, bar word PASS at
    (93,62)-(146,77). Side effect found: the six 0x380 word blocks are **also** a wall placard
    prop in the room - JP パス became EN PASS at (32,32)-(54,44), clipped by the screen edge
    exactly as the JP art was. Accepted (English prop text is not a regression).
  - accepted JP: title logo, brush name splashes, room props (manga cover (77,100)-(120,140)),
    the vertical 対局 marquee (213,0)-(223,160). Known open: Sai bubble 「1回 パスします」
    (bubble strips, in progress).
  - flagged, not graphics: the right-edge in-match HUD renders in the system 8x8 font and the
    JP 「り」 slot now shows a lone `i` above `0 / 7 OFF / 0 / OFF` - clipped by Sai's sprite
    and the panel edge in JP too, but the EN label may be truncated; wants a route check.
  - resolved (pass 26 follow-up): that HUD row is six 16x16 OBJ cells at y26 (x33-192,
    pal 8) drawn from the game's system font, decompressed into VRAM - its tiles match no
    ROM blob, so the lone `i` is a text/table question, not missing tile art.
- `python3 -X utf8 tools/check.py`: 36 passed, 1 skipped.

