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
| ring f11200 | ms_BEG/SETUP2 (BEGINNER SETUP, two words) | 4/1, 1/1 | 0/17, 28/0 | 8/7, 0/1 | ok |
| pad entries (9/13/19, BLACK/WHITE/NIGIRI/NONE) | KEEP | pinned | 0..9 | unchanged | see the table comment: the JP plate paints ink inside the cell rect, so the mask is not the word; decoded from the stage the EN words are centered (13/19 cols 7..25 of 32, NIGIRI 4/4) |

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

JP's own baseline on the same rows reports ms_SETUP 2/5, ms_ON2 3/6 and ms_BEG 4/1 off-centre - hand-drawn
JP art we do not touch, kept in the table as the reference column.

**Not yet measured** (the table's last comment block keeps the list): the in-match SELECT bar
(`gfx_tabs`/`gfx_barwords`), the records panel label (`gfx_panel`), the name-entry mode buttons
(`gfx_plate`/`gfx_platedrop`) and the link-setup menu rows (`gfx_linksetup`/`gfx_linkstartable`/`gfx_begpage`).
