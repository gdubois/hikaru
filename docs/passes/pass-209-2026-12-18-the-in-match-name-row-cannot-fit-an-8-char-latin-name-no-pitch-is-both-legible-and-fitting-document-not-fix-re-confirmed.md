## Pass 209 (2026-12-18) - the in-match name row cannot fit an 8-char latin name: no pitch is both legible and fitting; document-not-fix re-confirmed

Slice owner: NameBandWiden2. Assignment: docs/status.md §Next "in-match panel name row must
fit an 8-char name, known limit (e) part 1". Verdict up front: **the 8-char Latin name cannot be
fitted into the in-match side-panel name row by any non-invasive engine patch.** The field is
38 px in-panel against a 64 px run; the 8 px pitch is engine-native; a pitch simulation proves
no smaller pitch is both legible and fitting (glyphs fuse at pitch <= 6); a two-line row has no
vertical room. This re-confirms the pass-163 measurement and the pass-165 / ruling-39 / pass-100
"document-not-fix" conclusion with fresh on-screen evidence. No ROM change shipped; the slice is
returned to the coordinator as a design decision, not a fix.

### Repro (route + shots + the clip)

- Route: `tools/routes/freeplay_side.txt` (hub -> go salon -> 9x9 board vs 藤崎あかり; the right
  side panel is permanent, no key needed). Scratch ROM `work/gfx/p209/scratch.gba` (copy of the
  build), seeded save `work/gfx/p209/name8.sav` (name field `41 42 43 44 45 46 47 48` =
  `ABCDEFGH`, provenance pass-154/163 `save8_proof.sav`), run through `tools/mgba_run.py`.
- Shots `work/gfx/p209/repro/scratch_gba_f019500.png` .. `f021000.png` (frame-stable), zooms
  `zoom_fullpanel.png` (x165-240 y55-160 6x), `zoom_namerow.png`, `zoom_icon_start.png`
  (x176-200 16x), `zoom_rightedge.png` (x228-240 16x). OAM dump `work/gfx/p209/oam8.bin` +
  `oam8_rows.txt`; WRAM `wram8.bin`.
- Vision read of the player row (black-stone section, lower half of the panel,
  `zoom_fullpanel.png` + `zoom_namerow.png`): the 8-char name renders `A B C D E` complete
  inside the panel frame, `F` overlaps the right border (x233-235) and is clipped mid-glyph at
  the screen edge (x239, its right-most pixel lost), `G H` entirely off-screen. Matches
  pass-163 surface 1; the OAM dump confirms the eight cells at `x = 193 + 8i`.
- Regression baseline, same shot (`zoom_fullpanel.png`): the opponent's white-stone row
  (obj24-28, y71) shows the 5-char given name `Akari` at the same 8 px pitch, complete inside the
  frame - so 4/5-char names fit today and only the 8-char run overflows (pass-194). Any future
  fix must not regress that; `name4.sav` is seeded for the re-proof.

### Drawer pinned (addresses + geometry)

- **The row** is the black-stone (player) name row: OAM objects 29-36, `y = 116`,
  `x = 193 + 8i` (i = 0..7), eight 8x8 OBJ cells, `attr0 = 0x0047`-family, tilemap words
  `w1 = 0xEC5..0xECC`. Ink rows y116-122 (7 px cap height), one ink run per 8 px cell. The
  white-stone (opponent) row is objects 24-28, `y = 71`, same 8 px pitch, 5 cells (`Akari`).
- **Stone icon**: separate OBJ, black stone at x185-192 (vision-confirmed in
  `zoom_icon_start.png`); it pins the row start - the first glyph cell begins at x193.
- **Panel right border**: dark vertical frame at x233-235 (`zoom_rightedge.png`); the field
  *inside* the panel is x195-232 = **38 px**. Glyphs drawn past x233 sit outside the panel
  (that is the current `F`); the screen edge is x239.
- **Staging**: the OAM staging table is EWRAM `0x02005FD8`, cave-indexed `k = (r4 - 0x02005FD8) >> 3`
  (pass-179/196). The shipped beg hook (`tools/build_beg_oam_hook.py`: site `0x08005E18` ->
  C3 pitch-10 cave `0x08072628`, ring gate `0x08072700`, RSG blob `0x08072790..0x08072834`)
  rewrites `x = 79 + 10k` for records `k in [4,7]` - the name-entry display band. It does **not**
  touch the in-match name row, which is staged by the engine at its native 8 px half-width pitch
  (the record printer's half-width advance, pass-194).
- **Falsified lever** (carried, not re-run): the minimal trampoline on the printer path `0x285BE`
  blacked out the name-entry screen (pass-100 / ruling 39); the row width lives in the wram row
  table rebuilt per-frame and no ROM byte carries the clip or a scale flag.

### Measurement-based decision: no pitch is both legible and fitting

Glyph ink extracted from the repro shot (`repro/glyph_cells.json`, threshold lum > 200 on the
grey panel): within each 8 px cell A = 7 px (dx1-7), B = 5 px (dx2-6), C = 6 px, D = 6 px,
E = 5 px, F = 5 px. A pitch simulation re-placed the extracted cells on a panel-grey strip at
each pitch and the stack was vision-read (`repro/sim_all.png`, four rows top->bottom = pitch
8, 7, 6, 5; per-pitch `repro/sim_pitch8/7/6/5.png`). The sheet is gitignored, so the numbers are
carried in the table below:

| pitch | 8-char run | legibility (sim) | fits the 38-44 px field? |
|-------|-----------|------------------|--------------------------|
| 8 px (native) | 64 px | clean, well separated | **no** - overflows by ~26 px (the bug) |
| 7 px | 56 px | clean, separated | **no** - still overflows; from x193 H lands x235+ |
| 6 px | 48 px | glyphs touch / B-C-D fuse | **no** - H at the screen edge or on the icon |
| 5 px | 40 px | glyphs fuse into garble | pixel-fit but **unreadable** |

Geometric proof for pitch 6 (the last candidate that could fit): the 8th glyph H sits at
`start + 42`, its ink to `start + 48`; fitting the screen edge needs `start <= 191`, while the
first glyph A clearing the icon (ends x192) needs `start >= 192` - contradictory, so no start
x both fits H and clears the icon. Pitch 5 fits the width but the 7 px `A` overlaps its neighbour
by 1 px and the sim shows fused, garbled letterforms. **Decision: the smaller-pitch alternative
fails on legibility; the two-line alternative fails on space** (the row below, `PRISONERS`, sits
at y125 - nine px under the name row's y116, no room for a second 8 px line before the border).

### Dead ends (recorded so the next strip does not re-probe)

- **Widen the field to 64 px**: impossible. The panel is the rightmost element; the right border
  is already at x233-235 with the screen edge at x239. Best case (border moved to the edge, icon
  shifted left to the panel frame ~x180) yields ~52-58 px, still short of 64 px at the native
  8 px pitch - and the shift needs an art repaint of the panel band plus an OAM move of the icon.
- **Pitch 6 / 5 override**: see the table - fuses glyphs and/or collides with the edge/icon.
- **Two-line row**: no vertical room (PRISONERS at y125; the section border above).
- **Narrow-font swap** (the 4x6/5x7 stat font the `PRISONERS` label uses, pitch 5, 40 px for 8
  chars, no overlap): the narrow glyphs live in the BG tile block while the name row is OBJ
  cells; switching is BG->OBJ atlas surgery and the object tile-art offset is unresolved
  (pass-194 mask scan zero hits). Not a least-invasive engine patch.
- **Cave pitch override on the staging table**: the beg-hook mechanism (gate on record/w1, rewrite
  x) exists, but at the staging site the per-cell index within the row is not recoverable, the
  result at any fitting pitch is the fused/cramped render above, and per-row pitch overrides in
  the shared printer are the falsified surgery class (ruling 39 / pass 100 / pass 165).

### Consequence / what this hands back

Known limit (e) part 1 stands as **document-not-fix**. The only paths that would actually show an
8-char name are invasive and each contradicts a constraint or the user's ask: (A) accept the
limit; (B) repaint the panel band wider + move the icon (still needs a pitch that fuses glyphs);
(C) narrow-font OBJ atlas surgery (unresolved tile offset, invasive); (D) a scrolling/marquee
name like the name_warn banner (animation rewrite); (E) truncate entry to 5-6 chars (the user
asked for 8). Per the coordinator (2026-12-18) the decision is PENDING USER with these
measurements + the sim sheet; the slice outcome is a legitimate falsification completion -
document-not-fix re-confirmed with fresh on-screen evidence, no ROM change.

### Tests / tools

No pytest ships with this slice: it landed **no code and no ROM change** (the fix is blocked on
the design decision above), so there is no regression to pin - a geometry test here would only
re-assert the screenshot measurements, i.e. the length-grew / tautology class the testing
directive excludes. The measurement probes (`work/gfx/p209/measure_panel.py`, the inline pitch
simulation that wrote `repro/sim_all.png`) are one-off work/ scripts, not `tools/` tools, so the
"every tool ships a test" rule does not bind them. `tools/splitstatus.py --check` stays green
with the new pass entry + Pass-log line.

## Resolution (2026-12-18, post-commit correction)
The user chose option **A - accept + document** (recorded as decision 54 in docs/decisions.md):
the in-match panel clips long names, entry keeps the 8-char cap, dialogs keep half-width
rendering, known limit (e) part 1 stands. No ROM change; the slice closes as falsification.