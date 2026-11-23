# Name-entry instruction marquee (pass 20, 2026-11-23)

`『名前を入力し、決定ボタンを押してください』` - the scrolling prompt at screen y26-41 of
the name-entry screen (route `tools/routes/name_entry.txt`). Painted English by
`tools/gfx_marquee.py`, shipped in `patches/gfx_marquee.tsv`, wired into `build.py` since
pass 23.

## Composition: one HG\x05 record, seven 32x16 OBJ cells

The band is **not** BG text and not composed from a glyph atlas at runtime. It is one
`HG\x05` record, copied verbatim into OBJ VRAM, and drawn by seven OBJ cells:

    record 0x4FD52C  header 'HG' type 5, word[4] = 0x0400 (VRAM slot 0x10400),
                     word[5] = 0xE00 (length), word[6] = 14 (chunk count)
    payload 0x4FD5AC .. 0x4FE3AB    14 chunks of 0x100 B (8 tiles, 4bpp chunky,
                     low nibble = LEFT pixel, index 0 transparent, tiles row-major)
    copy  the 7-chunk (0x700 B) slice of the message being shown -> OBJ VRAM
          0x10400 + 0x100*j = tile names 32 + 8j. Message A = record chunks 0-6
          (byte-for-byte at f5800 of the JP ROM); message B = record chunks 7-13 in the
          *same* slot - verified at f8400 of `tools/routes/name_warn.txt`, where slot 2
          holds chunk 9, slot 3 chunk 10, ... slot 6 chunk 13 (slots 0-1 hold the blank
          chunks 7-8).
    OAM   entries 1-7, one shared y = 26 (cells are 16 px tall -> screen y26-41),
          x pitch 32; entry 0 is a different object (y = 7, the tab row).

Chunk **6 is the leftmost** 32 px and chunk **0 the rightmost**, so the seven cells form a
**224 x 16 canvas stored right-to-left**. OAM at f5800 of the JP ROM (screen x, name):
`(244, 32) (212, 40) (180, 48) (148, 56) (116, 64) (84, 72) (52, 80)`.

Ink uses **OBJ palette 5** (the same 16-entry RGB555 ramp the JP art writes into; the
compose.md §(c) note about `0x37EFC0` in the `HG\x05` container at `0x37E5E4` is that
ramp, not the art). The blue sentence paints with indices **1-7** (1788 of its ink pixels
are index 1 = mid blue); the second message uses **9-15** - a body of 9-14 (yellow to
amber) ringed by an outline of 15, 1180 of its 2768 ink pixels. The English capitals are
flat, one body colour each, matching the JP body rather than its outline: index **1**
(mid blue) for the prompt, index **9** (yellow, 248,248,48) for the warning.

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

The tile names never change while a message is up - the slot holds one message's 0x700-byte
slice and is only reloaded when the game swaps messages (see "Message B") - so the message
is *moved*, not recomposed: the seven cells keep their 32 px pitch and their shared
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
not 14.

## Proof of message A (pass 20: scratch ROM, before the stage was wired)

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

## Message B: reaching it (pass 23)

Chunks 7-13 are the **empty-name warning**, 「名前が入力されていません」. Trigger, identical
on the current build and on the JP base: reach name entry (which types two kana, because the
pad cursor starts on あ and each A selects it), press **B three times** to erase the field,
walk the cursor to the OK cell (`120 down`, `200 right`), press A. Shipped as
`tools/routes/name_warn.txt`; AGENTS.md's `name_*` wildcard already covers it. This is also
why `name_entry.txt` never showed it (the field holds ああ) and `name_decide.txt` did not
either (it presses B once, leaving one あ, and proceeds).

    python3 tools/p16_snap.py "build/Hikaru no Go (English).gba" \
        --route tools/routes/name_warn.txt --frames 10600 --at 8400 \
        --regions vram,oam,palette --out work/gfx/p20/warn2
    python3 tools/p20_band.py work/gfx/p20/warn --frames 7700,8000,8400,9000,9600

    f7400-7600  message A still in the slot, canvas passing
    f7700       message B loaded into 0x10400, canvas x   0..28
    f8400       canvas x   0..216 - whole sentence: NO NAME HAS BEEN ENTERED
    f9000       canvas x  64..224    f9600 canvas x 160..224    f10200 blank gap, then it cycles

Proof: `work/gfx/p20/proof_msgB_build.png` (x4 band crops f7700/f8000/f8400/f9000/f9600) and
`work/gfx/p20/warn_jp_band_f8400.png` (JP base, same frame, same position). Cold-boot
reproducible: two runs of the route diff **0 px** at f8400 (`ImageChops.difference(...).
getbbox() is None`) and OAM at f8400 is byte-identical across three runs.

Palette at f8400 (`--regions palette`, OBJ palette 5 at `0x2A0` of the 1024-byte dump) - the
indices the JP warning uses, and the one that ships:

     9  1BFF (248,248,48) <- painted   10 1BDF (248,240,48)   11 1F9F (248,224,56)
    12  1F5F (248,208,56)   13 231F (248,192,64)   14 22BF (248,168,64)
    15  267F (248,152,72)  <- JP outline colour, not used by the English paint

The house rule for this band is flat single-body ink (message A ships flat index 1), so the
warning's English takes the JP body's brightest colour, 9, rather than 15, which is the
Japanese outline colour - shipping 15 would make the warning orange where Japanese is
yellow. The JP body gradient 9-14 is a tint ramp no other painted label reproduces, so it
stays flat.

## Wiring

Done in pass 23: `"patches/gfx_marquee.tsv"` is the last entry of the stage tuple at
`build.py:42-44`.
