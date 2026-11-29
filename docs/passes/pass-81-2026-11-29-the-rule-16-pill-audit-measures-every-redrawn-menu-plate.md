## Pass 81 (2026-11-29): The rule-16 pill audit measures every redrawn menu plate

Pass 80 landed `pillalign.py` and the Options panel; this pass walks the rest of the redrawn-plate list it
left as comment rows. Every box row in `docs/qa/pillboxes.tsv` is the plate stage's own cell rect (RECORDS
entry `tile, screen x, screen y, tiles w, h`), never a reading off a shot, and the same rows are run against
the JP shot and the EN shot.

**Audit table** (margins = ink to box edge, left/right; JP column is the untouched original):

| screen | row | JP | EN shipped | EN pass 81 | verdict |
|---|---|---|---|---|---|
| 対局設定 ring f11200 | ms_AUTO/SETUP/ON/ON2/FX/BLACK/KOMI/KOMI2/NONE/HCAP/STONES/GAME/START/VAL55/BOARD_jp | 0..3 | 0..5 | same | ok |
| ring f11200 | ms_VAL9 (175,2)32x32 | 3/3 | 0/7 | 8/9 | fixed (centered) |
| ring f14080 | ms_VAL13 (175,2)32x32 | 2/4 | 0/7 | 8/9 | fixed (centered) |
| ring f14080 | ms_TENS13 (143,2)32x32 | 2/4 | 28/0 | 8/9 | fixed (centered) |
| ring f11200 | ms_BEG/SETUP2 (BEGINNER SETUP, two words) | 4/1, 1/1 | 8/7, 0/1 | same | ok - first measured once their ink was corrected to the plate's own 181818 |
| pad entries (9/13/19, BLACK/WHITE/NIGIRI/NONE) | KEEP | pinned | 0..9 | unchanged | see the table comment: the JP plate paints ink inside the cell rect, so the mask is not the word; decoded from the stage the EN words are centered (13/19 cols 7..25 of 32, NIGIRI 4/4) |
| SELECT-bar word f14070 | bw_word (64,61)112x16 | 42/43 | 44/45 | same | ok (centered by construction) |
| side panel f14000 | pn_top / pn_bot (185,79)42x23, (185,124)42x23 | 0,0 / 0,0 | 0,0 / 0,0 | same | ok (one indent) |
| SELECT-bar tabs f14070 | tb_PASS/END/GIVEUP/PAUSE/UNDO/SETUP (x=33,63,93,132,162,192) y=26 16x16 | h 0..2 / 1..3 | h 0..4 / 1..5 | same | ok (centered in the cell) |
| name-entry pad f6380 | pd_OK (208,144)32x16 | 8/9 | 5/5 | same | ok (OK centered) |
| plate strip f14070 | pl_GAME (194,1)28x12 | 2/2 h, 1/0 v | 2/3 h, 2/3 v | same | ok (centered by construction) |

**The ring value digits were the offender.** The board-size value cells carry bare digits (the 九 family
shares its tens block between 十三 and 十九, so "13X13" was impossible - pass 23's fix carries 9 / 13 / 19 as
digits over BOARD). They were placed to *hug the shared boundary* so the pair read tight: `9` and `3` glued
to the cell's left edge (0/7), `1` glued to its right (28/0) - one plate reading left-hugging next to
right-hugging. Rule 16 wants the letter centered in its cell, which is what each JP kanji is, so the three
RECORDS letter boxes moved off the hugging edge to the middle of the cell (`7,4,24,26`: the digit is 15x21 at
scale 3 and the box keeps a 1 px rim for its dark edge - a box out to the canvas edge paints dark specks over
the plate art's transparent holes). The digits now read 8/9, cell-for-cell where the JP kanji sat (3/3, 2/4),
at f11200 / f14080 / f15340 on the 9x9, 13x13 and 19x19 frames; all 19 measured ring rows are ok and
`pillalign.py --only ms_*` exits 0 on both value frames.

**Why ms_BOARD has no EN row:** the stage's `POSITIONS` moves the 32x64 路盤 cell from JP (207,0) to (170,0),
which overlaps the 32x32 value-digit cell at (175,2) - a box on the EN rect measures the size digit's ink as
well (h-margins 13/4 mixing two words). The JP rect at (207,0) is clean and reads 2/3; the EN word has no
enbox so `block()` centers it by construction. Recorded in the table rather than faked with an eyeballed box.

**Two surfaces needed no fix.** The SELECT-bar word box is `gfx_barwords`' whole painted canvas - the four OBJ
cells of its strip (x64..176, y61..77, ink index 7 = FFFFFF in both shots) - and `block()` centers the word on
the 112 px canvas (`px0 = (112 - width)//2`), so the one word up at f14070 measures the path all six take:
EN 44/45, JP 42/43. The free-play side panel's two label rows (PRISONERS above MOVES, in each player box)
already sit on one indent - the kana rows' own left edge x185 - in EN as in JP: 2 bands, indents 0,0, spread 0
in both shots. Their box stops at x226 because the value counter's OBJ art (x227, y87-93 / y132-139, the same
pixels on both sides) would otherwise read as a third band.

JP's own baseline on the same rows reports ms_SETUP 2/5, ms_ON2 3/6 and ms_BEG 4/1 off-centre - hand-drawn
JP art we do not touch, kept in the table as the reference column.

**The tabs needed no fix.** The six SELECT-bar tab cells are the frame's own OBJ entries 14..19: 16x16, y=26,
x = 33, 63, 93, 132, 162, 192, tile indices matching the six label blocks the stage names (ROM
0x4F5980..0x4F5C00) in PASS / END GAME / GIVE UP / PA USE / UN DO / SET UP order. The stage's ink index 7
renders as FFFFFF at those rects - proven pixel-exact by decoding the VRAM tiles: the index-7 pixel set
equals the shot's white pixel set at the same rect (PASS 38/38, GIVE UP 64/64, SET UP 49/49). All six read
centred in EN (h-margins delta <= 1, v 2/1); the JP art sits on the same rects.

**Not yet measured** (the table's last comment block keeps the list): the three link-setup stages. The boxes
are already in the repo, no OAM dump needed: `patches/gfx_linksetup_cells.txt` /
`patches/gfx_linkstartable_cells.txt` list every repainted 8x8 tile with its screen rect (`addr len x,y...`),
so each label's box is the union of its tile rects; `gfx_begpage.py`'s docstring and
`docs/re/graphics.md` ("Beginner setup page labels (pass 46)") pin each canvas' screen box and size. Shots:
`tools/mgba_run.py ROM --route tools/routes/multiplayer.txt --frames 7970 --shot 7970` (通信設定 up from
~f7150) and `--route tools/routes/beg_page.txt --frames 13000 --shot 13000`, JP ROM
`rom/Hikaru no Go (Japan).gba` and the scratch build; these are plain vertical menus, so the indent check
(`menu` rows) outranks centring - and `gfx_begpage` centres each word in its own canvas, which is the pill
case.

**The name-entry pad needed no fix.** `gfx_platedrop` keeps one label on that screen: the confirm cell's
`OK`, drawn at `OK_X/OK_Y` = (213,145) at 2x into the cell's own 32x16 tile grid (x208-240 / y144-159, the
`CONFIRM` tile list). ink = index 15, the JP glyph's own brightest index, FFFFFF on both shots: EN reads
5/5 h, 1/1 v - dead centre; the JP 決定 glyph on the same box reads 8/9, 2/6. The three JP mode-button
labels are *blanked* by the stage (ruling 36: only the A-Z mode is reachable), so that row carries no
redrawn text and gets a KEEP row. Route: `tools/routes/name_entry.txt` f6380 (`name_decide`/`name_softkeys`
stay on the room prompt - they never open the pad).

**The plate strip needed no fix.** `gfx_plate` repaints the in-match label 対局 -> GAME on a byte-mapped 8bpp
strip (one ROM byte per screen pixel, `tools/plate_map.tsv`) - there is no tile or OBJ map to read, so the box
*is* the stage's placement: its `--box` default `194,1,221,12`. The stage centers the 5x7 word inside that box
(`wx = x0 + (28 - 24)//2`, `wy = y0 + (12 - 7)//2` -> letters at x196-219, y3-9) and paints it with the byte
value the JP ink already used, which shows as 29252d in both shots (68 of its 71 letter-body pixels; 39 pixels
of the same colour are the JP kanji's strokes in the same box). EN 2/3 h, 2/3 v; JP 2/2 h, 1/0 v.
