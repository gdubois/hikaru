# Name-entry instruction marquee (pass 20, 2026-11-23)

`『名前を入力し、決定ボタンを押してください』` - the scrolling prompt at screen y26-41 of
the name-entry screen (route `tools/routes/name_entry.txt`). Painted English by
`tools/gfx_marquee.py`, shipped in `patches/gfx_marquee.tsv`, stage not yet in `build.py`.

## Composition: one HG\x05 record, seven 32x16 OBJ cells

The band is **not** BG text and not composed from a glyph atlas at runtime. It is one
`HG\x05` record, copied verbatim into OBJ VRAM, and drawn by seven OBJ cells:

    record 0x4FD52C  header 'HG' type 5, word[4] = 0x0400 (VRAM slot 0x10400),
                     word[5] = 0xE00 (length), word[6] = 14 (chunk count)
    payload 0x4FD5AC .. 0x4FE3AB    14 chunks of 0x100 B (8 tiles, 4bpp chunky,
                     low nibble = LEFT pixel, index 0 transparent, tiles row-major)
    copy  chunk k -> OBJ VRAM 0x10400 + 0x100*k = tile names 32 + 8k
                     (verified: a VRAM dump at f5800 of the JP ROM matches chunks 0-6
                     byte-for-byte at those addresses)
    OAM   entries 1-7, one shared y = 26 (cells are 16 px tall -> screen y26-41),
          x pitch 32; entry 0 is a different object (y = 7, the tab row).

Chunk **6 is the leftmost** 32 px and chunk **0 the rightmost**, so the seven cells form a
**224 x 16 canvas stored right-to-left**. OAM at f5800 of the JP ROM (screen x, name):
`(244, 32) (212, 40) (180, 48) (148, 56) (116, 64) (84, 72) (52, 80)`.

Ink uses **OBJ palette 5** (the same 16-entry RGB555 ramp the JP art writes into; the
compose.md §(c) note about `0x37EFC0` in the `HG\x05` container at `0x37E5E4` is that
ramp, not the art). The blue sentence paints with indices **1-7** (1788 of its ink pixels
are index 1 = mid blue); the second message uses **9-15** (1180 of 2768 are index 15 =
yellow). The English capitals use flat index 1 / index 15 to match the JP body colour.

The record holds **two baked messages**:

    chunks 0-6   blue   「名前を入力し、決定ボタンを押してください」  canvas columns 0..223
    chunks 7-13  yellow 「名前が入力されていません」                  canvas columns 0..139

Decoded canvases (`work/gfx/p20/jp_canvasA_x4.png`, `jp_canvasB_x4.png`) contain the
sentences and nothing else - no end caps, no decoration - so replacing whole chunks erases
the Japanese completely (the per-record component/box method of `tools/gfx_bubbles.py` was
not needed here).

## Sharing: nothing else reads these bytes

The 12 rows touch `0x4FD5AC..0x4FE3AB` only. That range is this record's payload: it is
loaded into the fixed OBJ slot 0x10400 for this band and nowhere else, and no other
`patches/*.tsv` row overlaps it (checked against every patch file in the repo). So
repainting changes only these two prompts - no other on-screen text, and no other screen.

The band's **frame and dither are separate BG1 art**, untouched by these rows (the 16bpp
map tiles compose.md §(c) matched verbatim at `0x3A3E24`, `0x3A3BE4`, `0x37F214`,
`0x3544D4`); the tint ramp at `0x37EFC0` is likewise untouched. The earlier pass-16 lead -
"an OBJ 16bpp pool at `0x4FD9A0-0x4FDCA0` answering a `--set 0xFF` sweep on the band" - is
this same payload, not a separate pool: that window is chunks 4-6 of the blue message, and
the art is 4bpp OBJ, not 16bpp.

## Scroll

The tile names never change while a message is up - the whole strip is loaded once - so the
message is *moved*, not recomposed: the seven cells keep their 32 px pitch and their shared
x slides **left** ~1 px/frame (JP f5800 x = 52 -> f6000 x = -148). The game keeps OAM x in
0..511, so cells that have left the screen report `x + 512` and are simply clipped by the
screen edge; once the 224 px canvas has passed there are blank frames (JP f5550, f5600,
f6600) and then a new pass enters from the right, ~400 frames per period. A cell at
`x >= 240` or `x < 0` is invisible, so at most ~200 px of the canvas is on screen at a
time - the full 224 px is never visible at once, in Japanese or English.

## Why the byte length is fixed

The load is a straight `word[5] = 0xE00` copy into the fixed slot 0x10400, and the chunk
table in the header fixes 14 x 0x100 at fixed names; the shipped rows are 1:1 in-place
swaps (`build.py:36` `assert len(new) == len(old)`, `build.py:37` the old-bytes drift
assert). So the English has to fit the same 224 px canvas, which it does:
`ENTER A NAME AND PRESS THE OK BUTTON` is 36 glyphs of the 5x7 capitals at pitch 6
= 215 px from x = 2, i.e. 9 px of blank at the right end of the canvas (padding with the
blank glyph - the JP sentence happened to use all 224 px). Glossary `決定` -> `OK` ✓.

shortcut: chunks 7-8 are blank in Japanese *and* English, so they ship no row - 12 rows,
not 14. The yellow message (chunks 9-13) is repainted so no Japanese remnant can survive
if a screen does load it, but I never saw it displayed: its chunks are absent from VRAM in
the `name_entry` and `name_decide` runs (through f20000) and those seven cells only ever
carry tile names 32..80 there, so its English is unproven on screen.

## Proof (scratch ROM, `build.py` does not apply these rows yet)

    python3 tools/gfx_marquee.py "rom/Hikaru no Go (Japan).gba" \
        --tsv patches/gfx_marquee.tsv --scratch work/gfx/p20/scratch_marquee.gba
    python3 tools/p16_snap.py <rom> --route tools/routes/name_entry.txt --frames 7000 \
        --at 5300,5450,5800,6200,6600 --regions oam,palette --out work/gfx/p20/{jp,en}
    python3 tools/p20_band.py work/gfx/p20/{jp,en} --frames 5300,5450,5800,6200,6600

`work/gfx/p20/proof_bands_jp_vs_en.png` stacks the band (y24-44) at x4, Japanese row then
English row for each frame; the canvas columns on screen are:

    f5300  cells x40..232  -> canvas x   0..200   "ENTER A NAME AND PRESS THE OK BUT"
    f5450  cells x18..82   -> canvas x 128..224   "RESS THE OK BUTTON"
    f5800  cells x52..244  -> canvas x   0..188   "ENTER A NAME AND PRESS THE OK B"
    f6200  cells x164..228 -> canvas x   0..76    "ENTER A NAME"
    f6600  cells x276+     -> nothing on screen (blank gap; empty in both languages)

`tools/p20_band.py` prints the cell x's and the canvas window from the OAM dump that
`tools/p16_snap.py` saves, and writes `f<frame>_band.png` for each side.
`tests/test_gfx_marquee.py` pins the 12 offsets to the chunk grid and each new block to
what `gfx_marquee.chunks()` paints.

## Wiring (not done here - build.py is not mine to edit)

Add to the stage tuple at `build.py:42-44`:

    "patches/gfx_marquee.tsv",
