## Pass 106 (2026-12-08): The underline hook's cave is consumed by text and the grid palette is a clean gradient, so both slices close negative

## The ask

Two user-visible options-screen defects were unblocked as slices, each gated on a scratch
proof or a documented negative:

- **Slice A** - "make all the underlining the same length", via the trampoline hook designed
  in `docs/re/underline-blit.md` (free-space cave at `0x087FC790`).
- **Slice B** - "remaining unclean (too dark or too light) grid edges", by probing whether the
  grid-line colors live in a palette a gfx stage can reach.

Both closed negative. No stage TSV ships, no rebuild; the build stays v0.7 (`fe9ff9fb...`).

## Slice A - the cave is gone, and the premise was already dead

The trampoline's home, `0x087FC790` (the repo cave, used by passes 68 and 98), no longer
exists. After the v0.3 text the trailing free run starts at `0x7FADD8`, so `0x7FC790` holds
character-string bytes - `65 73 2E 00 52 65 73 2E 00 41 6B 61 72 69` ("es.Res.Akari", 62 of
the first 64 bytes nonzero). A hook stage written there would clobber strings. The hook *site*
`0x3802` is itself text-independent (base==posttext), but the trampoline has no room.

Moot anyway: pass 102 already falsified the hook's premise (record->sheet is a hardware DMA,
pc=0x1C; sheet->screen is a PPU fetch - there is no CPU blit to intercept), and the real fix
target (the BG1 tilemap cells that set bar length) is runtime-written per pass 105, unreachable
from any stage TSV. Posttext does hold other zero runs (e.g. file offset `0x09FE81`, ~8 KB),
but the repo cave was chosen deliberately and the others' overlay-safety is unverified, and no
design exists to place there.

Close-out in `docs/re/underline-blit.md`. `tools/gfx_underline_hook.py` is kept as a design
artifact - it still targets the consumed cave and does not apply until re-pointed at a verified
free space. No `patches/gfx_options_underline.tsv`.

## Slice B - the grid palette is stage-reachable, but clean

The options background grid is driven by **palette block 3** (a dark-gray gradient). Test patch:
rewriting blk3 entries 2-13 to rainbow turns the whole grid rainbow
(`work/gfx/p106/shots/blk3test.png`), proving blk3 is the grid's palette. blk3 lives at ROM
`0x0853EF1C` (32 B, 16 colors), single copy and text-independent (base==posttext) -
stage-reachable; a lighter gray block 4 sits contiguously at `0x0853EF3C`. This refines pass
105's "grid unreachable": the grid's *tilemap* is unreachable, but its *palette* is.

No fix ships: blk3 is a smooth monotonic gradient (luminance 106->175, every step positive;
blk4 180->255), so there is no "too dark / too light" outlier entry to swap. The reported
unclean edges are not palette entries. The known too-dark grid-line defect was tile-data strays
fixed by pass 88 (`patches/gfx_plategrid.tsv`, 131 rows - re-verified this pass: applies to the
base ROM with 0 mismatches). Any remaining unclean edges are most likely strays that pass 88's
majority-face heuristic missed; a follow-up with a specific report (which lines, at what
position) should scan the plate sheet, not the palette.

Close-out in `docs/re/options-tilemap.md` (addendum). No palette TSV.

## Evidence (scratch, `work/gfx/p106/`)

- `posttext.gba` - v0.3-text-applied ROM; `0x7FC790` consumed (the Slice A blocker); free-run
  scan shows the trailing zone starts at `0x7FADD8`.
- `blk3test.gba` + `shots/blk3test.png` - rainbow test patch proving blk3 drives the grid.
- `pal.bin` - palette-RAM dump at the options frame (f5300); blk3/blk4 gradients read monotonic.
- `p88.gba` + `shots/p88_cmp.png` - pass 88's plategrid re-applied to the base ROM (131 rows,
  0 mismatches) for the Slice B tile-data comparison.