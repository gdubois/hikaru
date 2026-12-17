## Repro 189 nameentry rename plates
The two borked name plates (initial name entry + rename) - REPRO ONLY.

Owner: ReproPlate. 2026-12-17. Cold-boot WSL runs of `build/Hikaru no Go (English).gba`
plus warp-looker loads of the user's two states. Every shot below was read with vision;
RAM truth from EWRAM keypad object `0x0200B144` (u32 +0 state, +0xC mode @0xB150,
+0xD col @0xB151, +0xE row @0xB152, +0xF slot @0xB153, 4+ BE-SJIS pairs @0xB154).

Routes (all green cold-boot to their plate):
- `tools/routes/repro_nameentry.txt` - NE plate + per-step drive (shots f5080..f8252).
- `tools/routes/repro_rename.txt` - options -> RENAME plate + per-step drive (f5000..f6520),
  run with `--sav work/gfx/p189/repro_plate/user_save.sav` (profile name @0x2A0 = `61 00`
  half-width 'a' + filler pairs).
- `tools/routes/repro_nameentry_modes.txt` - pre-cap walk toward the old HIRA/KATA
  mode-code cells (row5 col7/col9).
- Tails (warp lookers only): `repro_nameentry_tail.txt`, `repro_rename_tail.txt`.

Shot dirs: `work/gfx/p189/repro_plate/{ne_steps,rn_steps,mode_steps,warp_ne,warp_rn}`.
RAM dumps: `work/gfx/p189/repro_plate/{w,rw,m}*.bin`.

## Band ink legend (pixel maps of y6-34, x78-172)
Band = dark purple strip. Two ink features exist: **caret** = white-outlined box
(~10 px wide, position tracks the write slot) and **tick** = small mark at the band's
left edge (x~87-97). Glyph ink (a legible letter) appears ONLY in the frozen warp-NE
state. "bar" below = uniform dark band with the caret gone.

## NE cold run (ne_steps) - per-step vision verdicts
| step | route action | shot | vision verdict | defect |
| --- | --- | --- | --- | --- |
| s0 | arrival, plate at rest, cursor 'A' | f005080 | plate full A-Z grid; band = tick + caret box; marquee not started; cursor yellow on 'A' | clean |
| s1 | press 'a' on 'A' cell | f005140 | band unchanged (tick+caret); cursor 'A'; marquee "ENTER ..." starting | D1 (RAM w5140: slot 1->2, buf pair1 = `60 00`) |
| s1b | drain shot | f005460 | band still tick+caret; cursor already on 'a' (rights move immediately, no drain delay) | D1 |
| s2 | 8 rights -> cursor 'a' cell | f005480 | cursor yellow on 'a' (row0 col8); band tick+caret; marquee left-cut phase | clean move |
| s3 | press 'a' on 'a' cell | f005540 | band unchanged tick+caret; marquee left-cut | D1 (w5540: slot3, pair2 = `82 81` full-width 'a') |
| s4 | 4 downs -> cursor '8' cell | f005720 | cursor on '8' (row4 col8); band tick+caret; marquee head phase right-cut | clean move |
| s5 | press 'a' on '8' cell | f005780 | band = tick + **bar** (caret gone, uniform dark); cursor '8'; marquee right-cut | D1 + D7 (w5780: slot4, pair3 = `57 00`) |
| s6 | 2 rights -> cursor '!' cell | f005860 | cursor on '!'; band tick+bar; marquee full line visible | clean move |
| s7 | press 'a' on '!' cell | f005880 | band tick+bar unchanged; cursor '!'; marquee left-cut | D1 (w5940: slot5, pair4 = `81 49`) |
| s8 | down + 3 lefts -> cursor row5 col3 | f006102 | cursor on row5 '*' cell; band tick+bar; marquee blank (scroll gap) | clean move (D8: 3 holds moved 7 cols, auto-repeat) |
| s9 | press 'a' on row5 col3 | f006162 | band tick+bar unchanged; cursor '*'; marquee head entering right | D1 (w6162: slot6, pair5 = `81 96`) |
| s10 | 2 rights (aim row5 col7) | f006342 | **cursor yellow on OK cell**, not row5 col7; band tick+bar; marquee FULL line | D4 (right-move on row5 jumps cursor to OK once slot>=6) |
| s11 | press 'a' (aim HIRA code) | f006402 | **plate gone**: press hit OK -> scene state 8; bedroom hub scene | D4 (accidental OK commit, w6402 st=0x8) |
| s12 | rest after exit | f006502 | bedroom hub, zoomed out; no plate | post-plate |
| s13 | 5 ups | f006562 | bedroom hub; hub cursor arrow near hanger | post-plate |
| s14 | 9 lefts | f006782 | bedroom hub; hub cursor left of desk | post-plate |
| s15 | press 'a' | f007162 | bedroom hub; hub cursor upper-left picture | post-plate |
| s16 | 5 downs | f007222 | bedroom hub; hub cursor upper-left | post-plate |
| s17 | 6 rights | f007442 | bedroom hub; hub cursor at keyboard | post-plate |
| s18 | 1 right | f007702 | bedroom hub; hub cursor center | post-plate |
| s19 | press OK-aim | f007762 | bedroom hub; hub cursor center | post-plate |
| s20 | press | f007852 | bedroom hub; hub cursor center | post-plate |
| s21 | rest | f008252 | bedroom hub; hub cursor center | post-plate |

## RN cold run (rn_steps) - per-step vision verdicts
| step | route action | shot | vision verdict | defect |
| --- | --- | --- | --- | --- |
| r0 | options plate | f005000 | OPTIONS menu: RENAME (yellow dot cursor), ERASE DATA, END; no band | clean |
| r1 | arrival RENAME plate | f005600 | plate full; band = **caret box only** (no saved-name ink); marquee "ENTER A NAME AND PRESS THE OK" **cut at right edge**; cursor 'A' | D2 (save name `61 00` seeded in RAM rw5600 but invisible) + D3 |
| r2 | rest | f005900 | band caret only; marquee line absent (scroll gap); cursor 'A' | D2 |
| r3 | press 'a' on 'A' | f005960 | band = tick + caret (caret shifted); marquee head entering right; cursor 'A' | D1 (rw5960: slot1, pair0 `60 00`) |
| r4 | 1 right -> 'B' | f006000 | cursor 'B'; band tick+caret; marquee right-cut | clean move |
| r5 | press 'a' on 'B' | f006060 | band tick+caret unchanged; marquee right-cut | D1 (rw6060: slot2, pair1 `61 00`) |
| r6 | 1 down -> row1 | f006100 | cursor row1; band tick+caret; marquee right-cut at "OK" | clean move |
| r7 | press 'a' | f006160 | band tick+caret unchanged; marquee FULL line | D1 (rw6160: slot3, pair2 `68 00`) |
| r8 | down+right -> row2 | f006260 | cursor row2; band tick+caret; marquee LEFT-cut ("...PRESS THE OK BUTTON") | clean move |
| r9 | press 'a' | f006320 | band = **tick only, caret gone**; cursor row2; marquee left-cut | D1 + D7 (rw6320: slot4, pair3 `70 00`) |
| r10 | rest | f006520 | band tick only; marquee head right; cursor row2 | D7 |

## Mode-cell probe (mode_steps) - pre-cap walk to old HIRA/KATA cells
| step | route action | shot | vision verdict | defect |
| --- | --- | --- | --- | --- |
| m0 | 5 downs + 7 rights (aim row5 col7) | f005610 | plate present; band = caret only; **no yellow cursor on row5** (RAM m5610: col=13 row=5, st=0x6 - cursor jumped to OK, state 6) | D4 + D5 (row5 right-moves jump to OK; (5,7) never holdable) |
| m1 | press 'a' (aim HIRA code) | f005670 | **plate gone** (st=0x8): press hit OK -> hub bedroom | D4 accidental OK |
| m2 | 2 rights | f005750 | bedroom hub | post-plate |
| m3 | press 'a' (aim KATA code) | f005810 | bedroom hub | post-plate |
| m4 | rest | f006010 | bedroom hub | post-plate |
Mode byte (`0xB150`) = 0 in EVERY dump of every run (w*, rw*, m*): the plate never swaps;
hiragana/katakana modes are unreachable on the A-Z grid plate.

## Warp lookers (never proof; compare only)
| state | shot | vision verdict |
| --- | --- | --- |
| name_entry_borked | warp_ne f000060 | plate; band = **legible white 'a' glyph ink at x87-97** + caret box x112-126; marquee "ENTER A NAME AND PRESS THE OK" **right-cut**; cursor 'H' |
| name_entry_borked | warp_ne f000460 | band IDENTICAL to f60 (new commit invisible); cursor moved rights; marquee right-cut |
| name_entry_borked | warp_ne f001082 | plate gone -> bedroom hub (frozen state's slot already >=6: first move jumped to OK, later press = OK commit) |
| rename_borked | warp_rn f000060 | plate; band = **tick mark only** (no saved-name ink); marquee FULL line; cursor 'O' |
| rename_borked | warp_rn f000460 | band tick only (commit invisible); cursor moved to row2; marquee right-cut |
Warp NE f60 proves glyph ink CAN exist in the band tilemap (frozen state) while every
cold commit fails to lay ink - the drop happens in the commit->tilemap path, not the
band renderer itself. Warp RN f60/f460 reproduce the user's "' filler instead of saved
name" exactly (tick filler ink, no name ink).

## Defect list (user-visible)
- **D1 - typed letters never render in the name band (cold, both plates).** Every press
  writes the keypad object (slot climbs, pairs fill: w5140/w5540/w5780/w5940/w6162,
  rw5960-rw6320) but the band ink never gains a glyph in ANY cold step shot
  (ne f5140-f6162, rn f5960-f6520). Warp NE f60 vs f460: frozen 'a' ink persists while
  new commits stay invisible. This is the user's "pressing a letter does not register".
- **D2 - saved name invisible on RENAME arrival.** Save 0x2A0 = `61 00` (half-width 'a')
  seeds the composer (rw5600 buf) but the arrival band shows only caret/tick filler ink
  (rn f5600, f5900; warp RN f60/f460). User's "' filler instead of a saved name".
- **D3 - header marquee clips at the screen edge in most scroll phases.** Right-cut at
  arrival and head phases (rn f5600 "…PRESS THE OK" cut at right edge; warp NE f60 same;
  ne f5780/f5880; rn f6000/f6100), left-cut in tail phases (rn f6260, ne f5940); full
  line only in some phases (rn f6160, ne f6342, warp RN f60). The user's "clipped at the
  right screen edge" is the scroll window, not a static layout error - but the arrival
  frame the user sees IS cut.
- **D4 - cursor auto-jumps to the OK cell, turning the next letter press into OK.**
  Jump on any cursor move once slot>=6, and on commit once slot>=7: ne f6342 (cursor on
  OK after 2 rights on row5), mode probe m5610 (col13 st=6); the following press commits
  and exits the plate with no user intent (ne f6402, mode f5670 -> hub bedroom).
- **D5 - hiragana/katakana mode buttons unreachable; plate never swaps.** Mode byte 0 in
  every dump; plate art stays the A-Z grid at every step; the old code cells (row5
  col7/col9) cannot be held (D4 jump); presses on row5 cells commit garbled chars with
  no mode change (w6162 `81 96`).
- **D6 - committed char codes garbled vs the pressed cell.** 'A' cell -> `60 00`
  (renders as the tick), '8' -> `57 00`, '!' -> `81 49`, row5 '*' -> `81 96`, RN 'B' ->
  `61 00` (w5780/w5940/w6162, rw5960-rw6320). Even with D1 fixed the glyphs would be
  wrong characters.
- **D7 - band ink artifacts without glyphs.** Caret box disappears leaving a uniform dark
  "bar" (ne f5780 onward) or a lone tick (rn f6320/f6520): the band's visible state
  changes on commits without ever showing the typed character.
- **D8 - auto-repeat inconsistency on left holds at row4/row5 boundary.** Three 4-frame
  left holds moved the cursor 7 columns (col10 -> col3, w6102 vs expected col7); right
  holds on the same row moved 1 col each (ne f5860->f6200 segment).

## Not defects (checked, clean)
- Boot nav to both plates (name_entry.txt nav + options nav) lands correctly every run.
- Cursor D-pad movement registers on rows 0-4 (ne s2/s4/s6, rn r4/r6/r8).
- OK cell commit exits the plate to the hub bedroom (ne f6402, mode f5670) - the commit
  path itself works; it is just reachable by accident (D4).