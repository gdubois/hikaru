## Pass 96 (2026-12-06): three coverage blind spots - the end button never opens and the name row never clips

## Ask
Three QA blind spots: (1) a credits/ending route, (2) a save-present kifu-list route (pass 50's
missing variant), (3) a long-custom-name route to the Name/Rank row with a clipping verdict
(pass 36 measured the row "left-anchored and clipping at 5 cells").

## 1. Credits: there is no credit roll; the terminal screen's END button does not open
Repo-wide grep (`credit|ending|staff` over docs/, glossary.md) finds only glossary decision 8
("Credits: stay Japanese where they are decorative kanji") - no staff-roll screen exists on this
cartridge. The only ending-shaped screen is the drawn marquee past END on the post-match kifu
summary: "ゲームを終了します / 電源をお切りください / B：タイトルに戻る".
Route `tools/routes/credits.txt` = win9_record body (43050 frames, win banked + kifu saved) +
tail `1500 - / 20 down / 300 - / 20 a / 2500 -` (len 47390). Presses during the summary fade are
swallowed (a settle of 1500 frames is required: a tail pressing at f43350/f43050 left the glove
on SAVE and the summary static to f45000 on both ROMs).
Verdict: the END press does NOT open the marquee on any routed tail - three variants (A at 43350;
settle+down+A at 44890; settle+down+800+A at 45370), frames to f47000, base and build: the summary
persists (f46500 and f47000 shots byte-identical, sha1 `c57ac48b`). The marquee was seen once this
session on an uncommitted probe tail and never reproduced, so no dialog frame is registered; the
route lands on the terminal summary with the glove on END.
Proof: `work/gfx/p92/shots/cred_base/Hikaru_no_Go__Japan__gba_f046500.png`,
`work/gfx/p92/shots/cred_build/Hikaru_no_Go__English__gba_f046500.png` (probe tails kept as
`work/gfx/p92/probe_cred2.txt`, `probe_cred3.txt` and `shots/pc2..pc4`).
Screen content: base carries drawn Japanese (棋譜 / 棋譜保存 / 終 / 第1局 概要 / 九路盤 / 九子置 なし /
14手まで / 黒中押し勝ち / 棋譜未保存 / name row 白 藤崎あかり); the build's copies of all of it are
English via the shipped gfx stages (GAMES / SAVE / END / No record / Game 1 / 9 / 9 Hd. None /
14 moves / +Res) - passes 92/94 work. Scope flag for the coordinator: on the build the kifu
summary name row reads "白 ★ Akari" where base reads "白 ★藤崎あかり" - the surname token is gone
with a clean end of string (no cut glyph, margin to the right edge):
`shots/ks_build_namerow.png` vs `shots/ks_base_namerow.png` (6x crops of y0-36). That is a
string/table defect (v0.3 western-order swap emptying the surname field the row reads), text
scope, not a graphics clip.
**Corrected 2026-12-07 (pass 98)**: there is no surname field and no order swap at work - the row
draws one NUL-terminated string (the v0.3 EN copy in place at the JP slot) through the record pointer
at `0x67888`, and the v0.3 string is simply the single token. The row field hard-clips at ~12.6 chars
(band edge x≈184, name from x≈45), so a full name is engine-blocked: ruling 39 in `docs/decisions.md`.

## 2. Save-present kifu list: routed
`tools/routes/kifu_saved.txt` = win9 body + `500 -` settle (len 43550). Cold-boot shots:
`shots/ks_base/...f033000.png` = not-saved kifu list (棋譜未保存), `...f043500.png` = save-present
record summary after the 棋譜保存 press; `shots/ks_build/...f033000.png` / `...f043500.png` = the
same two frames in English on the build. This is pass 50's missing save-present variant.

## 3. Name/Rank row: the 5-cell clip cannot fire - the source caps at four chars
Mechanism, measured: the typed-name WRAM copy at `0x0200B154` is four BE-SJIS pairs and the slot
counter at `+0xF` saturates at 4 with the buffer full (`work/gfx/p92/namecap_w.bin`; watchpoint
writes at f0 clear `pc 0x000770`, f4768 default-space fill `pc 0x060D3E`, f6011 scene-init copy
`pc 0x01AD76`). The SRAM profile name is the NUL-terminated SJIS at `0x02A0` (found by diffing the
game's own save after typing four chars, `type4.sav` vs `win1.sav`; the `0x690C` block an earlier
pass guessed is a duplicate a fresh profile clears). An 11-char injected name
(`work/gfx/p92/sav/longname2.sav`, "Akira Touya\0") renders as "Akir" - the f6011 copy truncates to
four pairs - so no string longer than four glyphs can ever reach the row from either input or SRAM.
Pixels (`shots/ln2_base` / `ln2_build` f7500, `shots/t4row_base` / `t4row_build` f7500, ink runs in
the y44-58 band): four full-width glyphs end at x128 with the rank block starting at x143 - 15 px
clear; a fifth cell would need x132-144 and collide, but cannot exist. Four Latin glyphs end at
x80 (base) / x84 (build). Zooms: `shots/ln2_base_namerow.png`, `shots/ln2_build_namerow.png`.
Verdict: pass 36's "clipping at 5 cells" is a source cap, not a pixel clip; nothing to fix in the
name-entry engine slice (no change made). `tools/routes/name_type4.txt` (types the 4-char cap, then
fails to reach the CRT from this path - header corrected with the failure record) and
`tools/routes/name_long.txt` (save-present boot with the injected name; header corrected to the
0x2A0 field and longname2.sav) are kept as probes.

## Registration
`tools/qa_tour.py` SCREENS gains `kifu_saved` [33000, 43500] and `credits` [46500]; the battery
grows to 21 screens. The credits row is the terminal summary, commented as such.

## Files
new: `tools/routes/credits.txt`, `tools/routes/kifu_saved.txt`, `tools/routes/name_long.txt`,
`tools/routes/name_type4.txt` (probes), `work/gfx/p92/sav/longname2.sav`;
changed: `tools/qa_tour.py` (SCREENS +2); engine: none.