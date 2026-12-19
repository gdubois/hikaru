## Pass 217 (2026-12-18): route weakness - games page down tap

Slice: RouteRepair (subagent). Owner files: tools/routes/record_games.txt,
tools/qa_tour.py (comment only), this entry, proof shots under work/gfx/p217/.
docs/passes/open-bugs.md and docs/status.md untouched (coordinator owns them);
tools/qa_shots.py and tools/vision_gate.py not run; nothing committed.

Battery rows touched: record_games (repaired), credits (verified, unchanged).

## record_games: the GAMES page opens, the old tail pressed A one row too high

Defect (2026-12-16 wave): work/qa/shots/record_games_en.png was byte-identical to
crt_record_en.png (md5 d2e0b02257187ab0440e8be7f4a2244b) - the route landed on the
panel state crt_record already covers. The route's own comment claimed the glove
"rests on the middle button" and that "any d-pad move inside the panel closes it"
(inherited from tools/routes/archive.txt).

Mechanism, pinned by probe routes work/gfx/p217/r2_walk.txt, r3_save_games.txt,
r4_panel_interact.txt and shots s_r0/ s_r2/ s_r3/ s_r4/ (built ROM, read-only runs):

- The panel opens with the glove on the STATS row, middle column (above GAMES).
- D-pad taps inside the panel MOVE the glove and never close it: s_r2 f8300/f9200/
  f10600 keep the panel open across right/left taps (glove column-snaps
  DETAILS/GAMES/END); s_r4 f8350 keeps it open after one DOWN tap, glove slid onto
  the GAMES button. The archive.txt "any d-pad move closes it" claim is falsified.
- A on a button responds only with the glove ON the button row: s_r0 (A on the GAMES
  column, stats row) nothing; s_r2 (A on DETAILS column, stats row) nothing; s_r3
  (1-record save seeded, rec8_copy.sav, A on GAMES column, stats row) nothing.
  The pre-217 tail was exactly this s_r0 case - hence the byte-identical shot.
- s_r4 down-then-A on GAMES OPENS the GAMES list page (f8650): record rows ("No
  record" cold), 1/24 pager, replay button, END; glove lands on END. A right tap
  walks the glove to END, A on END returns to the panel (f9150), A on the panel's
  END does nothing (f9950).

Fix: tools/routes/record_games.txt tail is now `20 a` (panel opens) / `300 -` /
`20 down` (glove onto the button row) / `300 -` / `20 a` (GAMES page opens) /
`2500 -` settle, shot frame unchanged at 10400. tools/qa_tour.py SCREENS row
unchanged (same route, same frame); comment updated to the mechanism.

Proof (built ROM): work/gfx/p217/s_fix/Hikaru_no_Go__English__gba_f010400.png,
md5 3d2f0b9509093553c5da8cd7ac5c612e, NOT crt_record's d2e0b022. 8x reads
(fix8_hdr_games/no_record/pager/replay_end/rows.png, stacked fix8_sheet.png):
GAMES, "No record", "1/24", END all clean Latin; four empty slot icons + dashes;
kifu icon + dash; glove on END. JP side (s_fix_jp/...f010400.png) reaches the same
page: 棋譜 / 保存されていません / 1/24 / 棋譜再生 / 終了 - the route works on both ROMs.

Surfaced gap, NOT fixed here (art/text slice, out of this pass's scope): the EN
GAMES page's replay button reads 譜再生 - CJK art on the EN build, absent from
every text/*.tsv (grep 譜再生 / 再生 / REPLAY, 2026-12-18). The JP source word is
棋譜再生 (4 glyphs), so the EN cell is also glyph-corrupted/truncated, cf. the
pass-213 atlas-repack wrong-glyph class. The repaired battery row will gate this
word from here on.

Battery note: record_games_en.png pixels change with the repair; if the kanahunt
count moves off 0 the qa_kana.tsv pin needs re-recording at the coordinator's
battery re-shoot.

## credits: stale ledger line - the route reaches its screen, clean

Ledger claim (2026-12-16 wave): credits.txt never reaches its screen, shot
byte-identical to kifu_saved. False on the current tree: md5s differ
(credits_en.png 9b78f785296d592fc09bfd70951a7fca vs kifu_saved_en.png
0c7a0d1d91e741ad9bb21c0cb2737100), and docs/status.md records both rows
vision-verified clean 2026-12-14.

8x vision read of work/qa/shots/credits_en.png text regions (cred8_sheet.png):
top names (star + A, star + Akari), GAMES header, Game 1 card (9 / 9 Hd. / None /
14 moves / Black +Res.), 1/24 pager, SAVE, END with the glove ON END - the
intended terminal kifu summary per the route comment, clean Latin, no garble. The
two rows differ by glove step (SAVE vs END): distinct shots of two intended states
of the same terminal screen. Disposition: ledger line STALE, route stands, no
change made. (The drawn marquee stays dormant art, documented in the route header.)

## Checks run

- pytest tests/test_session.py tests/test_build_scratch.py -q: 13 passed, 5
  skipped (emulator-gated skips on win32).
- mgba_run proofs on the built ROM (and one JP-rom run) above; SRAM writes stayed
  in work/gfx/p217/rec8_copy.sav (scratch copy), repo SRAM untouched.