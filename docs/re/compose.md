# Composed / baked in-match text (pass 16)

Scope: the blue SELECT-bar word (パス 終局 投了 中断 待った 初手), Sai's in-match
bubble sentences, and the name-entry instruction marquee
『名前を入力し、決定ボタンを押して』.

## Headline

There is **no runtime glyph-composition text renderer** for these three surfaces.
All three are **pre-baked tile strips stored verbatim in ROM** and copy/DMA-loaded
into fixed VRAM slots; the "string" *is* the picture. That is why they are not
Shift-JIS (`jp_left.py --sjis --gba-ptrs` = 0 runs) and why no tile-index array
exists in wram/iwram. The pass-15 "four tiles per glyph at unrelated offsets"
observation is an artefact: those offsets are **canvas tiles of one baked strip**,
not glyph records.

## (a) SELECT-bar word — solved, patched-proof

Six blocks, 0x380 bytes each, stride 0x380 (contiguous, no gap):

    k   JP     ROM base
    0   パス   0x4F5D4C
    1   終局確認 0x4F60CC
    2   投了   0x4F644C
    3   中断   0x4F67CC
    4   待った 0x4F6B4C
    5   初心者設定変更 0x4F6ECC

The copy lands in OBJ VRAM 0x10500. Canvas = **112 x 16 px at screen x64-176,
y61-77** = 28 tiles of 8x8, 4bpp chunky (low nibble = left pixel), index 0
transparent, ink ramp 1..7 (7 = brightest stroke).

Tile order inside the block (measured per-tile, 24/24 tiles, each window
0x20 -> one 8x8 bbox, `mgba_sweep.py --route tools/routes/freeplay.txt --shot
13850 --from 0x4F5D4C --to 0x4F604C --step 0x20 --set 0xFF`): four OBJ cells
stored **right-to-left**, each cell's tiles row-major (2 rows of 8x8):

    block +0x000  cell A  x160 w16  (4 tiles)
    block +0x080  cell B  x128 w32  (8 tiles)
    block +0x100  cell C  x96  w32  (8 tiles)
    block +0x180  cell D  x64  w32  (8 tiles, its second row sits at +0x200..)

i.e. the JP word 「パス」 ink is in cells C and D (x96-128, x128-160); cells A
(x160) and the rest are empty canvas. The six tab glyphs (16x16, 0x4F5980+0x80k)
are a *separate*, already-English family in the `HG\x05` record at 0x4F593C
(spanning 0x4F5940-0x4F5C7B) — see pass 13.

Mutation proof (`tools/p16_paint.py`, 5x7 capitals from `tools/gfx5x7.py`,
scratch ROM `work/gfx/scratch_word.gba`, 648 bytes changed):

    word 0 -> PASS, word 2 -> RESIGN, word 4 -> UNDO
    f13850 (freeplay)  265 px changed  bbox (80,62)-(134,75)
    f18000 (match_tabs) 347 px         bbox (80,61)-(134,76)
    f20600 (match_tabs) 433 px         bbox (80,61)-(142,76)

    shots: work/gfx/p16/mut/f013850.png f018000.png f020600.png
    crops (JP | English, 3 pairs): work/gfx/p16/mut/bar_compare.png
    baseline (unmutated) freeplay shot: work/gfx/p16/base/f013850.png

Shipped: `tools/gfx_barwords.py` paints the six 0x380 blocks in place into
`patches/gfx_barwords.tsv`; `build.py` applies that stage after the other gfx
stages. Centred text, 5x7 capitals, 112 px canvas fits ~18 capitals. Live proof on
the built ROM (`tools/routes/freeplay.txt` f13850 -> PASS, `match_tabs.txt` f18000
-> RESIGN): work/gfx/p17/bar_en.png, bar_en2.png.

## (b) Sai's bubble - seven baked sentence strips (repainted, pass 21)

Seven sentences, each one baked 4bpp strip - an `HG\\x05\\x00` record whose header is
`0x10 + 8*chunks` bytes, payload at record + 0x38 - copied verbatim into OBJ VRAM
0x10880 with the action bar's OBJ cells. The records are the word-3 pointers of the
action-menu node table at **0x2CDB30** (20-byte nodes, word 2 = the 5x7 bar word,
word 3 = its sentence strip). The record pointers are at
**0x4F7B84 0x4F8254 0x4F8B8C 0x4F9C34 0x4FB05C 0x4FC104**; node 0 (0x2CDB30) holds its
pointer inline. Payloads (record + 0x38) and spans:

    0x4F7284 0x900  1回 パスします              0x4F8BB4 0x1080  終局しても良いか…
    0x4F7BB4 0x6A0  投了します                  0x4F9C5C 0x1400  前回の自分の手番を…
    0x4F828C 0x900  対局を 中断します            0x4FB084 0x1080  初心者設定を…
    0x4FC12C 0x1400 現在このメニューは…

(`0x4F5C7C`, the record the first tile-match found, is the bar frame - 9 blocks of
blank fill, no text.) The earlier strip list - 0x4F7304, 0x4F7C34, 0x4F830C, 0x4F8C34,
0x4F9134, 0x4F9434, 0x4F9534, 0x4F9CDC, 0x4FB204, 0x4FB904 - is WRONG: it read the
first byte of the little-endian word-3 pointer as part of the address
(+0x4F7C34 -> 0x4F7BB4, +0x4F8C34 -> 0x4F8BB4, +0x4FB904 -> 0x4FB084, +0x4FB204 ->
0x4FC12C, +0x4F830C -> 0x4F828C, +0x4F7304 -> 0x4F7284, +0x4F9CDC -> 0x4F9C5C;
0x4F9134/0x4F9434/0x4F9534 are bar-word records, not strips).

Repainted in place (same tile count, no OAM change): `tools/gfx_bubbles.py` ->
`patches/gfx_bubbles.tsv`, applied by `build.py`, guarded by
`tests/test_gfx_bubbles.py`. Per-strip block maps and tile order are in
`docs/re/graphics.md` §Bubble sentence records. Bubble ink is OBJ palette index 1,
interior 15, index 0 transparent; the English is centred in the JP ink box (largest
8-connected component of index <= 6 not touching the canvas edge).

## (c) name-entry marquee - RESOLVED pass 23: one 224x16 right-to-left canvas, see `docs/re/marquee.md`

The record is at **0x4FD52C** (payload 0x4FD5AC), not 0x37E5E4 - that other HG05 record is the
static NEW/LOAD/EXIT word. There is no string->tile-index table: the seven 32x16 cells copy the
canvas chunks verbatim (`0x10400+0x100*k`), so painting is in-place. Everything below is the
pass-16 dead end, kept so the same sweep is not repeated.

Container: `HG\x05`-framed record at **0x37E5E4**, payload **0x37E5F4-0x37EFF3**
(0xA00 B), 16bpp. Band = BG1 y26-39, scrolling, shot at f6200 on
`tools/routes/name_entry.txt`.

Zeroing every 0x40 window in 0x37E400-0x37F400 changes the sentence **only at
0x37EFC0**: 577 px, bbox (164,26)-(240,40) — i.e. that 64-byte window is the
16-entry RGB555 ramp that tints the whole marquee, not art. The marquee's 8x8
**16bpp map tiles match ROM verbatim** at 0x3A3E24, 0x3A3BE4, 0x37F214, 0x3544D4
(`tools/p16_bgmap.py --band 0,24,240,16 --bg bg1`), i.e. the glyphs live as
verbatim 16bpp tiles in the same pool family as the in-match chrome. The
string -> tile-index table was **not** located.

Minimum patch for (c) without the table: repaint the glyph tiles in place,
letter-by-letter in map reading order. Enumerate them with:

    python3 tools/mgba_sweep.py ROM --route tools/routes/name_entry.txt --shot 6200 \
        --from 0x3A3000 --to 0x3A5000 --step 0x80 --set 0xFF

## Atlas / Latin / blank slots

Not applicable: these surfaces carry **their own art**, there is no shared glyph
atlas, so "Latin A-Z present?" and "blank glyph slots?" have no meaning here.
Repainting in place needs no new space; the word blocks are contiguous (the
0x4F604C-0x4F60CB window I earlier called a gap is actually the last cell's
second tile row). Sheets: `work/gfx/p16/mut/bar_compare.png` (JP vs English, the
only rendered sheet needed for (a)).

## What did NOT work

- SJIS / GBA-pointer search for the sentences: 0 hits (re-confirmed; the strings
  do not exist as text anywhere).
- Searching wram/iwram dumps for arrays of OBJ tile indices (u8/u16, both
  orders): nothing — no composed string exists to find.
- "4 tiles per glyph, so 4-tile records with a container base / tile-list index":
  wrong premise. The pass-15 hits (0x4F5EF4, 0x4F5F10, 0x4F5F6C, 0x4F5F8C ...)
  are consecutive canvas tiles of the baked word strip; every stride/-4 model
  derived from them is a dead end.
- `HG` type-02 records (table 0x449900-0x44A600) as the paint source for this
  screen: not it (unchanged from pass 15).
- Tracing the writer of the marquee tile map with `tools/p16_watch.py`:
  mGBA's Python `core.memory.vram` view is 0x18000 bytes, so BG-map writes past
  it are invisible through that view; would need the raw ffi buffer
  (`core._native.video.vram`, 0x20000). Not attempted.
- Zero-sweeping the marquee container for art: only the palette answers, so the
  glyph art is outside 0x37E400-0x37F400.

## Tools (pass 16 helpers; committed in 26c283777c)

`tools/gfx_barwords.py` (bar-word repaint, now a `build.py` stage; written as
`tools/p16_paint.py` for the proof), `tools/p16_snap.py`
(cold-boot route + shot + region dumps at arbitrary frames), `tools/p16_objmap.py`
(OAM decode + tile->ROM map; fixed the `--box` filter that silently matched
nothing when `--box` was omitted), `tools/p16_blockmap.py`, `tools/p16_bgmap.py`,
`tools/p16_16bpp.py`, `tools/p16_vramtiles.py`, `tools/p16_watch.py` (see caveat).
