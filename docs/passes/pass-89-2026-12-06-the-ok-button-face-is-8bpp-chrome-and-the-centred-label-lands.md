## Pass 89 (2026-12-06): the OK button face is 8bpp chrome, and the centred label lands

User ask, open since pass 75: the name-entry `OK` label is not centred in its cell and its ink
overhangs the button's bottom border. Pass 87 bounded it ("the record carries only tile rows
y144-159; sweep B proves the upper tiles are not in the next record block either") and left it
OPEN. Both halves of that bound were wrong, and finding out why is this pass.

## What the sweep missed

Sweep B walked contiguous `0x20` blocks after the HG-04 record. The button's face is not in that
record at all: it is drawn by the **chrome record** (`sentinel`'s 8bpp grid, `0x40` blocks) -
face cells at `0x3E26E4/0x3E2724/0x3E2764` (y128), `0x3E2EE4/0x3E2F24/0x3E2F64` (y136),
`0x3DF824/0x3DF7E4/0x3DF024` (y144), map `work/gfx/p89/chrome_ok_map.tsv`. Each block is 64
bytes for 8x8 px: **8bpp**, not 4bpp. Face grey = `0xE7-0xE9`, blank half `0x00`, white ink
already present elsewhere in the record (`0xFF`, e.g. the `0x3E1EE4` bevel dash at y120).

First stamp attempt packed 4bpp nibbles into those blocks: the engine read every byte as one
pixel and the label came back as three black bars across the face (`work/gfx/p89/ok102_8x.png`).
Byte-histogram of the block settled the depth; the trap is now in `docs/skill-gotchas.md`.

## The change

- `tools/gfx_bandtext.py`: `--bpp 8` (decode = bytes, encode = bytes, 64-byte tiles). The
  4bpp branch added mid-pass was dead by the end (nothing stamps 4bpp) and was removed.
- `patches/gfx_okcenter.tsv` (new stage, last in `build.py`'s `GFX_STAGES`): 9 chrome cells
  stamped `OK` (house font, `--tracking 1 --fg 255 --yoff 5` -> ink y133-145, centred in the
  visible face y125-156) plus the 8 CONFIRM tiles of the `0x3E9044` record (`gfx_platedrop`'s
  list) blanked to transparent, killing the old bottom-hung label (ink y145-158, overhanging
  the y156 border).
- Build `eb092380fa48c3ef896ca2feed9269fe61828d0c`. Cold shot f4600,
  `work/gfx/p89/ne104/Hikaru_no_Go__English__gba_f004600.png`, 8x crop
  `work/gfx/p89/ok104_8x.png`: white `OK` centred on the chrome face, no overhang, old label
  gone. (A >200-grey pixel scan is useless on this crop - the bevel highlight and face share
  the range; the crop is the proof.)

## Also settled this pass

- The user's three tool questions, answered in chat: render-at-coordinates exists
  (`gfx_bandtext --box`/`--yoff`), size exists (`--size`, house font DotGothic16), and a
  2-point line painter does not exist on purpose: every line in this art is an axis-parallel
  bar (`gfx_bar.py`, `gfx_bandtext --bar-align`) and the only diagonals are pre-existing bevel
  chrome that must not be redrawn. The END-bar overhang case is already covered by
  `gfx_bar --straighten` (pass 87); no manual surgery remains un-toolled.