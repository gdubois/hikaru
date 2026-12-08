# Free regions: code-cave survey for the kifu-name engine slice

Survey pass (2026-12-08), base ROM `rom/Hikaru no Go (Japan).gba` (8 MB, sha1 pinned in
`rom.sha1`) vs the built image. Tool: `tools/gfx_freereg.py` (ranked candidates + logic
selfcheck; `tests/test_gfx_freereg.py` gates it). Probe:
`python3 -X utf8 tools/gfx_freereg.py --top 12`. Nothing here ships: no TSV, no ROM change,
no build - classification and survey only (ruling 39's engine slice stays queued).

## Method

A candidate run must pass four filters:

1. **Run**: maximal run of one repeated byte >= 64 B (regex, C-speed).
2. **Stage TSV**: no `patches/*.tsv` row touches it - old *and* new column spans, merged
   (2133 spans over 27 stage files).
3. **Pointer superset**: no 32-bit LE word anywhere in the base *or* built ROM points into
   it - every byte offset (four shifted views, unaligned included), `0x08xxxxxx` range,
   thumb bit0 irrelevant. This is the same superset that blocks the 22 pointed W/B rows.
4. **Writer diff**: the built image must not write there (catches v0.3-text-consumed space
   that no stage TSV declares).

Rejections on the full ROM: 4050 runs -> header 0, tsv 76, built 1, pointed 168 ->
**3805 candidates**. The pointer filter is the strict one: 168 runs are directly targeted.

Known hole (carried by every candidate below): the superset catches *direct* targets only.
A run sitting inside a larger block that is copied wholesale (a tile atlas referenced at
its base) passes the filter - only a VRAM sweep proves such a run truly unused.

## Ranked candidates (tool output, top 10)

```
rank     offset     len  byte  clearance  prev -> next target  align
   1  0x04d94ec    4608  0x11       8192  0x04d084e -> 0x04dc6ec  yes
   2  0x04a60e8    3868  0x11          0  0x04a5b60 -> 0x04a7004  yes
   3  0x075cce5    3154  0x00       1001  0x07564c0 -> 0x075dd20  no
   4  0x05270d4    3088  0x00          0  0x0524038 -> 0x0527ce4  yes
   5  0x07584e5    2686  0x00       8229  0x07564c0 -> 0x075dd20  no
   6  0x075b4e5    2673  0x00       7626  0x07564c0 -> 0x075dd20  no
   7  0x0759ce5    2658  0x00      13785  0x07564c0 -> 0x075dd20  no
   8  0x0756ce5    2650  0x00       2085  0x07564c0 -> 0x075dd20  no
   9  0x04c36ec    2564  0x11        554  0x04c2815 -> 0x04c431a  yes
  10  0x0766b31    2378  0x00      10255  0x0764322 -> 0x076adb8  no
```

Structural reads (neighborhood dumps + `docs/re/graphics.md` zone map) veto the raw leaders:

- **0x11 runs (ranks 1, 2, 9)**: `0x11` = flat palette-index tile pixels; rank 1's run is
  bounded by live 4bpp art (`aa 7a 77 66 ...`). Graphics panel - never free.
- **0x075xxxxx family (ranks 3, 5-8)**: ~0x1800 period, each zero run carries sparse `e1`
  markers - a tilemap-like structure, not dead space. All unaligned anyway.
- **0x0766b31 (rank 10)**: bounded by an 8-byte-stride sparse table - same pattern.
- **0x07e3258 / 0x07e4258** (ranks ~13-14, 1911 / 1919 B, aligned, clearance 4444 / 2369):
  inside the bubble/rank-up atlas zone (`0x7E8948..0x7EEDE8`, live 4bpp chunky tiles per
  graphics.md); the zone is 4KB-periodic with live art bands (`e1`-`f6` pixel values)
  between the zero gaps. Largest clean aligned runs *outside* graphics-adjacent data, but
  atlas tiles may be tilemap-referenced - usable only after a VRAM sweep proves the gaps
  unused. Runner-up, not chosen.

## Chosen region: `0x087F1F04`, 652 B

| property | value |
|---|---|
| file offset | `0x07F1F04..0x07F218F` (652 B, `0x00`) |
| alignment | 4-byte aligned start, zero pad |
| pointer evidence | **0 words target inside**; nearest targets `0x07F1C50` (692 B before start) and `0x07F2190` (exactly at the run end, exclusive - do not write past it) |
| stage TSV | untouched (old+new columns) |
| built diff | base == built here |
| zone | between the padstone table (`0x7EF000..0x7F1900`, live) and the trailing free run (`0x7FADD8`+, pass 106); below the documented repoint/free region `0x7FADE0..0x7FC77B` (graphics.md) |

Why this over the bigger atlas runs:

1. **Empirically proven cave.** Pass 100's trampoline probe wrote to `0x7F1F04` (Minim2)
   and the screen did not poison - the blackout traced to the hook site `0x285BE`, not the
   cave; the no-hook control (Bclean) rendered normally. No other candidate has on-machine
   evidence of overlay-safety.
2. **In documented free space**, not inside a live atlas or tilemap.
3. Clean under all four filters, aligned, with pointer clearance on both sides.

What it can host: 652 B of stackless code. That is trampoline-scale - pass 100's was three
instructions - plus a small row-entry/data table. Enough for the kifu-name engine slice's
hook (below); not enough for a large relocated engine. If the slice outgrows it, the runner-up
`0x07E3258` (1911 B) is the next door, gated on a VRAM sweep.

Cave risk, stated plainly: the trailing zone is managed relocation space and v0.3 text
consumed `0x07FC790` (the old repo cave) exactly this way (pass 106). `0x7F1F04` sits below
the current trailing-run start and survived the text application, but if text is ever
re-applied or repacked, re-run this survey before trusting the cave.

## Kifu-name hook feasibility (names + addresses; not implemented)

Draw path (pass 98/100, `docs/re/kifu-name.md`; addresses re-verified against the base ROM):

- Record pointer `0x67888` -> JP string slot `0x679F8` (word reads `0x080679F8` - verified).
- Instantiation `0x28424` (add_object): string pointer lands at `[obj+8]` (store `0x28512`,
  wram object base `0x02010894`); per-object bounds `+0x12` (glyph count) / `+0x16`
  (weighted width) measured by `0x28A64`.
- Every frame `0x5DB0`/`0x5F08` walk the object list and blit rows through the generic text
  printer `0x28590` (call site `0x285BE`, verified in ROM as `68 38 31 01` =
  `ldr r0,[r7]; adds r1,#1`), writing BG map rows from the wram row table `0x0200551C+0x7C`
  (12-byte entries: x `+0x7C`, y `+0x7D`, width u16 `+0x7E`).
- The clip is the band at x~184 (row-width clip: a vertical mid-glyph cut, proven by the
  repointed 14-char name, `work/gfx/p100/s2/`). Field ~139 px (x45..x184) at ~11 px/char.

Row font: two half-width glyph tables, stride 32 at `0x0806CF7C` vs stride 128 at
`0x0808A584` (both present, first glyphs blank - verified); tile rows 8/4/`0x10` picked by
bit2 of the object's `+0x1A` at `0x28626`-`0x2863A`, table selected at `0x28BC0`/`0x28BFA`;
bit2 is set at instantiation `0x28486`-`0x28498` (ORRS pattern verified) from the per-frame
row-entry flags - never from a ROM byte.

**Hook A - font swap (per-row scale).** Wire a per-row scale flag through
`0x5DB0` -> `0x28424` -> `+0x1A` bit2 so the name object alone selects the other glyph table
(stride 32 `0x0806CF7C` vs stride 128 `0x0808A584`). A screen-wide flip would shrink all
four card rows (forbidden); it must be per-object. Hook lives on the instantiation path.

**Hook B - origin shift / widen.** Re-patch the row entry after the per-frame builder
(walker `0x5DB0`/`0x5F08`, first-nonzero writes at f8108 from pc `0x005EE2`, lr
`0x005DAB`): widen the width u16 `+0x7E`, shift x `+0x7C`. The map span must also grow past
x184 into the card art - a layout change, not a byte swap; the row table is wram, rebuilt
every frame, so the hook must re-patch after the builder runs.

**Falsification caveat (pass 100, binding).** A BL hook at the printer call site `0x285BE`
blacks the name screen even when the trampoline repeats the original two instructions exactly
(Minim/Minim2; suspected runtime check/copy of that code window). The printer path is
hook-dead. Hooks A and B therefore target the instantiation (`0x28424`) / row-entry builder
(`0x5DB0`/`0x5F08`, pc `0x005EE2`) - neither falsified, but each needs its own falsification
probe on a scratch ROM before anything ships. Trampoline home: `0x087F1F04` (above) - the
same run pass 100's trampoline occupied.

## Re-run

`python3 -X utf8 tools/gfx_freereg.py --top 12` (add `--min N`, `--tsv-dir`, `--built` to
shift filters). Logic selfcheck: `--selfcheck` or pytest (`tests/test_gfx_freereg.py`).