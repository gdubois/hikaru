## Pass 195 - banner drawer pitch + colour

Slice: docs/passes/open-bugs.md 2026-12-17 (pass-194 block) - the name-entry warn
banner (`name_warn` route f8400) carries two open cosmetics: (1) colour - EN glyphs
render yellow while the JP banner at the same route/frame renders orange-red;
(2) pitch - ledger claim: "EN half-width ASCII draws at the banner drawer's
full-width advance, so letters sit with a one-glyph gap between them while JP
kana fill the cell". Verdicts up front: **colour = fix candidate proven on
scratch** (ink entry-index restore, 5-row TSV + applier + gate on disk,
uncommitted); **pitch = dead lead** - the ledger premise is falsified by column
scan: EN letters sit 1px apart (tighter than JP's filled cells), and a full-width
re-lay would overflow the band. Nothing in build/, patches/ or tools/routes was
changed; all proofs ran on scratch copies.

## The drawer, pinned

Banner art = `patches/gfx_marquee.tsv` chunks 8-12 (rows 8-12 of 12), ROM
offsets `0x4FDEAC, 0x4FDFAC, 0x4FE0AC, 0x4FE1AC, 0x4FE2AC`, 256 B each = 8x8 4bpp
tiles, 5x7 capitals. Chunk identity proven by ink arithmetic: the EN redraw's
ink-nibble count over these five chunks is 54+73+77+77+72 = 353 ink nibbles,
which is the 24-glyph string "NO NAME HAS BEEN ENTERED" at ~15 ink px per cap;
chunks 1-7 (ink nibble 1, blue under the banner palette) do not render on this
screen and were left untouched.

Palette pin (from `--dump palette` at f8400 on both ROMs; note the layout: in
this libmgba build the 1024-byte palette dump carries the 256 colors at byte
offset 512, bases 0-15 of the *second* half are the live ones - a lookup over
bytes 0-511 finds neither observed ink). The banner palette is base 4:

- e9  = (222,213,0) 8-bit -> the EN on-screen banner yellow
- e10 = (222,189,0), e11 = (222,180,8), e12 = (230,164,8), e13 = (230,148,8),
  e14 = (230,123,16) -> a yellow-to-orange ramp
- e15 = (230,98,24)  -> the JP on-screen banner orange-red

JP banner art (TSV old hex, chunks 8-12) uses nibbles 9-15 per glyph: body
nibble 15 dominant (counts 131/131/138/147/128), nibble 9 as the core
highlight (60/73/77/77/72), 10-14 as ramp edges - the two-tone blocky kana look.
The EN redraw collapsed the whole glyph onto flat nibble 9: same palette base,
same entry as JP's highlight, but as the *only* ink. That is the colour seam:
the redraw picked the fill/highlight entry where JP's glyph body is e15.

## Colour fix candidate (proven)

Swap ink nibble 9 -> 15 over the five chunks (monochrome orange-red EN caps).
A single-ink 5x7 monoline cannot reproduce JP's two-tone ramp; the ramp needs
an outline pass (art redesign), out of scope for a cosmetics seam. JP's
dominant on-screen read is orange-red, so flat e15 lands in the JP colour
family; contrast on the grey band measured fine (scan below).

- Candidate: `work/gfx/p195/candidate_banner_colour.tsv` (5 rows, decimal
  offsets, old = EN art nibbles {0,9}, new = {0,15}).
- Applier: `tools/banner_colour_apply.py` (verifies old_hex against the source
  ROM per row before writing; refuses stale candidates).
- Proof ROM: `work/gfx/p195/scratch_colour.gba` (copy of `scratch.gba` +
  candidate, sha1 e55efce1ecf9d6c3553e80b57d3f3b2471eb71d0).
- Pixel proof on `work/gfx/p195/colour/scratch_colour_gba_f008400.png`
  (`tools/banner_ink_scan.py`): yellow rule 0 runs (was 20); orange rule 20
  runs of width 5 at the identical x positions (26,32,44,50,56,62,74,...);
  ink pixel (231,99,24) x353 = the swapped nibble count exactly.
- Vision read of the patched frame: "NO NAME HAS BEEN ENTERED" in orange-red
  monoline capitals on the grey band, one line, no clipping; alnum keypad rows
  and OK box untouched; purple name field untouched.

## Pitch verdict: dead lead

Column-ink scan of the banner band (y24-44) on both raw f8400 shots:

- EN (pre-patch, yellow rule): 20 ink runs, each 5px wide; intra-word gaps 1px;
  word gaps 7px; advance 6px (run starts 26,32,44,50,56,62 / 74,80,86 / ...).
  Letters sit 1px apart - tight, reading as one word-group, not "one-glyph gap".
- JP (orange rule): a single contiguous run x24-162 (139px) - 13 full-width
  kana at ~10.7px cell with strokes touching; the kana fill their cells.

So the EN drawer's advance is already half-width (6px cell); the ledger's
"full-width advance" premise is false. The sparse look beside JP is glyph size
and style (5px monoline vs 10px blocky kana), not stride. Re-laying EN into
full-width cells is arithmetically closed: 24 chars x ~11px = 264px > the 240px
band, overflow; the 6px monoline is the only fitting lay-out. No seam to fix;
keeping the drawer as-is.

## Regression

Patched scratch vs pre-patch scratch, same routes/frames, pixel diff:

- `name_entry` f6300: diff bbox None (identical).
- `repro_pass190_fix` f5400 (commit path): diff bbox None (identical).

The banner chunks render on no other routed surface, as expected.

## Shot table

| Shot | Route | Frame | Reading |
|---|---|---|---|
| work/gfx/p195/en/scratch_gba_f008400.png | name_warn | 8400 | pre-patch EN: yellow monoline banner over alnum keypad (vision, zoom reads earlier this session) |
| work/gfx/p195/jp/Hikaru_no_Go__Japan__gba_f008400.png | name_warn | 8400 | JP: orange-red two-tone banner, contiguous 139px ink run |
| work/gfx/p195/colour/scratch_colour_gba_f008400.png | name_warn | 8400 | patched scratch: orange-red monoline banner, keypad/name field untouched (vision read above) |
| work/gfx/p195/reg_nameentry/scratch_colour_gba_f006300.png | name_entry | 6300 | pixel-identical to base run |
| work/gfx/p195/reg_commit5400/scratch_colour_gba_f005400.png | repro_pass190_fix | 5400 | pixel-identical to base run |

## Dead leads recorded

- BG map hunt: vramfull 0x1C000 all zeros; `mgba_run --help` puts the BG maps at
  0x18000+ but a u16-density scan found no structured 32x32 block (tile-data
  noise won). Dropped: the banner art is ROM-side, the map was never needed.
- VRAM nibble mask-scan for the EN 'N' shape over the VRAM diff regions
  (0xB300-0xDA00, 0x10600-0x10B00): no hits - the banner tiles are not in
  those regions. Dropped.
- Palette lookup over dump bytes 0-511: no match for either observed ink; the
  live palette sits at dump offset 512. Layout pinned, not a dead end.
- The ledger's pitch premise itself (see verdict above).

## Tools kept

- `tools/banner_ink_scan.py` - column-ink run/gap scan of a shot band.
- `tools/banner_colour_apply.py` - verified 3-col TSV applier for scratch
  candidates.
- `tests/test_banner_colour.py` - gate: applier old-verification, scanner
  grouping, JP-base body-entry-15 ramp pin, candidate TSV swap shape. 4 passed.