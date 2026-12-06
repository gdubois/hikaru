## Pass 93 (2026-12-06): the link menu's queued BG-layer slice was already closed - measured, nothing painted

The dispatch named two targets on the 通信設定 (link-cable) screen - the cyan dialog block and
the name-plate kana - as "BG-layer Japanese text that earlier passes left behind", queued in
`docs/status.md` "In progress" as "needs BG-layer work (queued, not dispatched)". Both were
closed before the queue bullet was written, and the screen needs no paint. Measurement, not
assumption: build `71e212ff…` (HEAD `4d71267`), cold shot at f7970 of
`tools/routes/multiplayer.txt`, byte-identical to the battery's `work/qa/shots/multiplayer_en.png`.

## What the screen reads

`LINK SETUP` / plate `A A` over `Rank` + star / cyan dialog `STARTING LINK PLAY.`
`CHECK THAT THE CABLE IS` `CONNECTED CORRECTLY.` / `CONNECT` / `RETURN HOME`. The JP base shot
of the same route frame differs in exactly four label bands and nothing else (10336 px):
y4-40 x18-230 (title + plate), y47-97 x33-207 (dialog), y105-133 x23-80, y136-151 x21-93
(the two menu rows). `tools/qa_kana.tsv` pins this shot's kana-ink count at 0. Crops and the
JP|EN diff: `work/gfx/p93/` (`shot7970_3x.png`, `jp_top.png`, `diff_jp_en.png`,
`plate_en_8x.png`).

## Where each target closed

- **Cyan dialog block**: pass 32 painted it - `patches/gfx_link_dialog.tsv` (106 rows,
  `0x3C2FF4+0x1260`), wired in `build.py`'s `GFX_STAGES`. The sibling records the same
  `0x2CF250` table holds (failure / connecting / friend prompt / conn / setup / startable /
  saved1-3) were lettered in passes 61 and 64 (`gfx_linkmsg.tsv`, `gfx_linkfriend.tsv`,
  `gfx_linkconn.tsv`, `gfx_linksetup.tsv`, `gfx_linkstartable.tsv`, `gfx_linksaved1-3.tsv`);
  every `gfx.linkmsg*` row in `docs/text-index.tsv` is `painted`. The dialog band's changed
  columns reach x195 - JP's third line tail (き+ください) is blanked to plate grey there.
- **Name-plate kana**: no longer draws as kana. Ruling 36's AZ keypad side effect renders the
  default placeholder through the latin keypad table as `A A` (plate crop above; the same
  code-generated string the game-2 pass-84 watch cites at `crt_record` f13000). The glyph bank
  `0x093304+0x80` is the player-name font, ruled `out-of-scope` in pass 59 - painting it would
  corrupt the name everywhere it appears - and `gfx.linkname.plate` stays `out-of-scope`.

Pass 32's note that "the thin bracket at the box's right edge (x~190-206, y88-104) survives as
JP decoration" does not match the measured pixels: neither ROM draws a bracket there, and the
two-pixel gloss speck at (196,93) is identical in the JP and EN shots (outside the diff).

## The change

None to the ROM: no stage TSV, no `build.py` wiring, no `text-index` row (a new stage with no
row fails `tools/check.py`), and the build is untouched - "0 px moved outside the boxes" holds
trivially. The deliverable is the standing-state correction: the stale queue bullet in
`docs/status.md` is closed here so the next session does not re-dispatch it, plus this entry.