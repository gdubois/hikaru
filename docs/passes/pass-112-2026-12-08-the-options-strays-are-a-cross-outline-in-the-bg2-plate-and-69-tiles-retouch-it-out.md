## Pass 112 (2026-12-08): the options strays are a cross outline in the BG2 plate and 69 tiles retouch it out

## What the user reported

`build/messy_options.ss0` (playtest on v0.7.3): the RENAME / ERASE DATA / END page still
reads messy - stray dark-grey fragments around the labels, uneven underlines, unclean grid
edges. The dispatched OptionsPage slice came back with an evidence-backed negative on
painting and a positive identification of the strays.

## What the strays are

A large plus/cross outline decoration baked into the BG2 plate (ROM `0x5E90C0+`, sampled by
a sequential tilemap at `0xF000`, cell(r,c) = tile 32+32r+c, 8bpp). Most of the cross hides
behind the labels; the arms peeking out are the "L-brackets" and the dash right of the
ERASE DATA underline. The plate is byte-identical between the JP base and the EN build at
tile 0 - the JP label バックアップ初期化 is wide enough to cover the cross, the shorter EN
labels expose it (the JP options screen is clean: `work/gfx/pA/jpopt.png`). The cross bytes
are intermixed with the grey-ramp grid texture (bytes 50-78), no separable byte, so the
grid "seams" are inherent texture, not corruptible lines.

The underlines are a separate dead end, already settled by passes 102/105/106: the bar
length is the runtime blit span (widest painted cell x143; ERASE DATA reaches x207), the
upload is a DMA tile-sheet write with no CPU blit to intercept, and pass 102's trampoline
cave was consumed by text. Equal lengths need a new hook - dispatched as UnderlineHook.

## The retouch

`tools/gfx_crossretouch.py` decodes the BG2 sheet tile-major, masks the cross by byte class
(49s plus phase-52s at `x%18==10` / `y%18==6` inside the label-panel window; the lattice at
phase 11/7 never carries 49 and face never carries 52), and repaints each cross pixel from
local texture: lattice pixels from the neighbouring lattice line one period away (then a
+-8 walk), face pixels from their plateau neighbour, three step-corner intersections from a
clean 3x3 neighbour. It emits `off<TAB>old<TAB>new` rows for the touched tiles as
`patches/gfx_crossretouch.tsv` (69 rows), last in `GFX_STAGES` so its old column matches
the post-all-stages image.

Byte diff vs the pre-retouch build: 1147 bytes, all inside sheet `0x5E90C0-0x5F90C0`,
69 tiles, address range `0x5EABC0-0x5F153F`. Screen diff at f5300: 382 px, bbox
y24-111 x64-173 - labels, underlines, lattice and lower panels untouched.

## Two traps the slice hit, fixed before commit

- Its first `build.py` edit dropped `patches/gfx_gridlines.tsv` from `GFX_STAGES`
  (the three wiring gates failed: `test_every_stage_file_is_wired_into_the_build`,
  `test_every_stage_file_is_applied_by_build`, plus the two textindex gates because the
  new stage had no catalogue row). Restored, and the catalogue row `gfx.options.crossretouch`
  recorded with `tools/textindex.py --found` + `--md`.
- The slice's own scratch proof predates the stage-order fix; the shipped build was
  re-shot cold at f5300 (`work/qa/zoom_retouch_shipped.png`, 3x): strays gone, grid reads
  as continuous ramp, underlines still uneven (hook pending, by design).

## Gates on the retouched build (`8a9dab0`)

- `tools/check.py`: 344 passed / 6 skipped (two new: `tests/test_gfx_crossretouch.py`).
- Battery re-run after the stage change (`work/qa/battery_retouch.log`, 21 rows): the SAME
  set is unchanged (boot, archive, title, modes, hub); every DIFF is a known text/label
  screen, so the retouch touched nothing on the shared sheet beyond the options panel.
- `tools/smoke.py`: ok, final frame has content.

## Residual risk

The retouch is texture inpainting, not a restoration of JP art: where the cross overlapped
the JP label window the original pixels never existed for EN to restore. The three
step-corner intersections use a 3x3 fallback neighbour; if a future zoom shows a flat patch
there, revisit those tiles first. The underlines remain uneven until UnderlineHook lands a
runtime hook - painting cannot fix them (pass 102, re-confirmed by OptionsPage).