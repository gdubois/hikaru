## Pass 97 (2026-12-07): the underline is five rows in two tile rows and the record has no cells beyond the bar

## The ask

User report item 2d from the options-screen cleanup: make all three underlines (RENAME,
ERASE DATA, END) the same length. Pass 91 left it open ("the record's ink runs do not line up
with the measured screen spans"). This pass measures why, asks the user under corrected data,
and closes it with a ruling and zero byte changes.

## The bar is five pixel rows, fed by two tile rows

Pixel dump of the options shot (`work/gfx/p96/shots/..._f005300.png`, columns x70/x100/x130):

| screen rows | RENAME | END | source |
|---|---|---|---|
| y30-32 / y102-104 | teal (74,231,206) x3 | teal x3 | rows 6-7 of the band tile row (y24-31 / y96-103) + row 0 of the tile row below |
| y33 / y105 | blue (0,107,255) x1 | blue x1 | row 1 of the tile row below |
| y34 / y106 | purple (90,16,148) x1 | purple x1 | row 2 of the tile row below |

The band tile rows carry only rows 6-7 of the bar (the `aaaaaaaa` rows pass 86 rectangularised).
The blue and purple rows - and the third teal row - live in the **next** tile row:
`work/gfx/p91/am91.tsv` tiles 114-121 (cells x64-127, y32-34) under RENAME and tiles 1-4
(cells x64-95, y104-106) under END. Those cells cover **exactly the current bar spans and
nothing beyond**: there is no record cell at x128-143 y32-34 or x56-63 y104-106.

## The test paint proves the wall

`work/gfx/p96/bar_test.gba`: rows 6-7 of the four extension tiles (13, 87, 96, 97) painted
`aa aa`. Shot diff bbox (56,30)-(144,104): the teal rows extend to x143 (RENAME) and x95
(END), but the blue/purple underlay stays at x64-127 / x64-95 - the extensions render as teal
spikes with no underlay (`work/gfx/p96/zoom_rename_bar_test.png`, `zoom_end_test.png`).
A complete bar cannot be drawn longer than the lower-row cells allow.

ERASE DATA is the counter-case that explains the record's own geometry: its bar's five rows
all live in **one** tile row (y64-71, rows 2-6 of tiles 33-51), so its run of 19 tiles can be
as long as it likes - and the shipped build already draws it full: pixel check at x56..206,
y66-70 shows teal x3 + blue + purple across the whole span. The "144 px (x60-203)" figure
carried in earlier notes was stale; the bar has been x56-207 (152 px) all along.

## Physical maxima and the ruling

| bar | physical max | shipped |
|---|---|---|
| RENAME | x64-127 (64 px) | same |
| END | x64-95 (32 px) | same |
| ERASE DATA | x56-207 (152 px) | same |

Equality of all three is only possible at 32 px (END's max), i.e. stubs under a 62 px and a
144 px word. The ask was put to the user with this corrected table (the first ask carried a
wrong two-row reading and offered spans that do not exist). Ruling 2026-12-07: **max** -
keep RENAME/END as shipped, ERASE DATA already at max; each bar as long as its word allows,
which is how the Japanese original reads. Nothing to paint; the equal-underline half of the
user report closes as impossible-by-record, documented here.

## Tool added

`tools/gfx_tilecell.py` - the inverse of the shared `probe_zero.py`: paint every byte of the
named tile(s) in a scratch ROM, shoot, and the shot-diff bbox is the screen cell that tile
feeds (NO CHANGE = cell off-screen or unused). Used to map the extension tiles' cells;
probe fills are whole-tile constants, so it answers placement, not partial paints.

## Evidence

- `work/gfx/p96/shots/bar_test_gba_f005300.png` vs the baseline shot; zooms
  `zoom_rename_bar{,_test}.png`, `zoom_end_{base,test}.png`.
- `work/gfx/p91/am91.tsv` (tile -> screen cell map) rows 1-4, 33-34, 50-51, 108-121.
- Pixel dumps quoted above, from the coordinator build `f7ec7848…` at options f5300.