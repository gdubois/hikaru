# Pass 168 (2026-12-15): band-plate widen GO - record table resolved at 0x0200551C stride 24, span is template-driven, trial pending

The 8-char reland gate: the name band plate is 5 cells (80 px, purple #39107B, screen x81-159) and
clips glyphs 6-8 on the grey. This entry consolidates the four-turn probe chain (168 -> 168d); the
scratch trial (168e) is pending. Scratch-only throughout (work/gfx/p168*, work/gfx/p168c/); no
build.py / build/ / qa_shots.

## Verdict

**GO.** Right of the plate on the band row is grey gradient chrome plus the band's own engine-drawn
empty-cell bracket markers - no non-band art occupies the widen span (x160-208). The glyph writer
already places glyphs 6-8 (they render on the grey today with the input stack applied); the clip is
purely the plate art. The surgery is template-level, not tilemap edits and not a ruling-44 repaint.

## Band-row cell map (168, re-measured 168c)

- x0-80 (display cols 0-9): grey gradient chrome. x81-159 (cols 12-21): purple plate, y4-22, 5 cells
  at 16 px pitch; dark top border y3 under the plate span only.
- y25: full-width dark divider #525252 (scene chrome the plate sits on).
- x160-239 (cols 22-31): grey chrome + engine-drawn empty-bracket markers (overflow scenes draw them
  at x160/176/192/208, 16 pitch); markers are tilemap entries that vanish when cells fill.
- Adjacent scene art: grid at y~55, left blue dashes start x~20 y30+. Nothing on the band row.

## Writers pinned (168b)

- Band composer fn `0x080041FC` (thumb): entry loop `0x080041A2`, row loop `0x080043F8-0x4452`,
  2-bit cell-type discriminator (glyph/marker/empty) at `0x080042BE`.
- Display is a per-frame DMA2 blit from row builder `0x08005F08` (copy helpers `0x08007474/0x08007460`);
  commits write zero staging rows - glyphs ride the blit. (168c later proved the blit is not the clip.)
- Input copy loop `0x08060DD4` (r4 = EWRAM 0x0200DFF8) + `0x08254C4`.

## Input stack reproduces; clip is plate art (168c)

- Live-8 stack from `work/gfx/p166/nameentry_live8_hook.tsv` (8 rows, old bytes asserted) + two
  trampoline fold retargets (`0x080725BE 0B->1D`; `0x080725D8-DB B5F724FF->10E00000`) reproduces the
  proven scratch byte-identically.
- 8 commits land at 0x0200DFF8; **no reboot on the 7th commit**; confirm completes; scene exits.
- 8 glyphs render (5 in plate + 3 on grey x161-208) - the glyph writer needs no per-commit patch.
- The coordinator brief's gate-lift address `0x7F0D8` was a phantom; the documented lift is
  `0x0801AA4E/0x0801AC82/0x0801AC8C` = (7,7,8).

## Record table resolved; span is template-driven (168d)

- Record table = EWRAM `0x0200551C`, stride 24 (wrapper `0x3474` literal @ pool 0x34A8); scene ptr =
  base + idx*24 + 0xC (exact, rem=0 x3). Three rows compose at scene init via wrapper `0x3474`:
  idx0 = the band (rec[0x0C] sub bit7 clear -> no width adjust; rec[0x16]=1 source tile base;
  rec[0x18]=5 row bound -> staging rows 0x40-0x140 = band region), template **0x37F004**
  (5x `43 12 11 11` cell groups + chrome margins, 64 B); idx1 = chrome dither row; idx2 = empty.
- Width-mechanism correction: `rec[0x1A]` (offset 26) reads 2 bytes past the 24-byte record = the
  next record's [0x02] (records overlap, hand-packed). 168b's "(rec[0x1A]>>4)*16 = 5->80" does not
  apply to the band - idx0 skips the width loop. **The 5-cell span is template-driven.**
- Template pointer is not a ROM literal (abs/offset scans zero hits) -> scene-builder runtime data.
- Plate face is code/DMA-authored at scene init (word `0xFFFFE1E5` reaches VRAM 0x1280-0x1300 via the
  DMA blit loop; source tile base = rec[0x16]<<6). No ruling-44 repaint needed.

## Surgery shape (pending 168e)

1. Widen band template 0x37F004 5->8 cell groups (+3x `43 12 11 11`, +12 B; row is 64 B and full -
   reclaim trailing `0x11x20` padding slack or restructure margins). Pin the template load via a
   contents watchpoint (ramwp GPR prints mask &0xFFFFFF, killing pointer extraction); exclusivity
   rides the same watch.
2. Widen the staged face run + DMA length so 8 cells of face reach 0x1280.
3. Glyph side: no change - the force stack already writes 8.
4. Markers: marker cell count must learn 8; covered-cell suppression vs draw-on-plate decided in the
   surgery pass.

## Dead leads preserved

- `ramwp --frames` is TOTAL not window (the early "0 hits" falsification scare); ramwp GPR prints mask
  &0xFFFFFF; dmawp.py is EWRAM/IWRAM-only; bgmap.py map-base bitfield wrong (true base = BGcnt bits
  3-4); map@0x0000 zero-test invalid (staging + per-frame rewrite).
- Template pointers absent from ROM as 32-bit abs AND offset literals - dead as static repoint
  targets. 0x34AC pool misread (true pool 0x34A8). `0x43F8` region as plate authoring loop = it is
  the DMA blit (168b attribution corrected). Tile-index brute scans = ROM noise. mGBA Thumb BP pc =
  bp+3 (masked bp+2). DISPCNT per-BG disable diff; identical-run map scan; 8bpp uniform theory; OAM
  near band (zero objects); bgmap palette-window attribution (contradictory, open).

## Next

168e: template-origin pin (contents watchpoint at scene init) + exclusivity, then the scratch trial
and the 8-commit / 4-char / RENAME shoots with vision reads.