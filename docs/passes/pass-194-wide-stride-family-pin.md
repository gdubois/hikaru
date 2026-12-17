## Pass 194 - wide stride family pin

Slice: docs/status.md §Next queued item (pass-188 measurement, U4) - "the in-match side-panel
name row and the name_warn banner draw EN ASCII at full-width wide pitch, while the record
printer draws the same names at the correct 8px half-width pitch". WRAM fact carried in from
pass-188: the name bytes are contiguous ASCII, no pairs, so any pitch difference is a
drawer stride/mode or tile-index choice, not data. Surfaces routed: `freeplay_side` f41000
(panel), `name_warn` f8400 (banner). Verdict up front: **neither surface draws at full-width
pitch on the current build.** The panel name row is a half-width 8px-pitch OBJ row; the
banner is baked marquee art at ~6px/char advance (narrower than the panel row). The wide
impression on both surfaces is a comparison artifact (panel: bearing against the 5px stat
labels; banner: comparison against the JP full-width banner). The real EN/JP divergence on
the banner surface is not pitch at all - it is the OK-gate validator stride patch plus a
nopped erase store, pinned below, with a one-instruction fix candidate proven on scratch.

### Surface A - in-match side-panel name row: half-width 8px OBJ row, not wide

Pin (build = `build/Hikaru no Go (English).gba`, copied to `work/gfx/p194/scratch.gba`;
OAM dump `work/gfx/p194/oam_41000.bin` at f41000, route `tools/routes/freeplay_side.txt`):

- The name row is five object entries, OAM slots 24-28: `attr0 = 0x0047` (y = 71),
  `attr1 = 0x00C1 + 8i` (x = 193, 201, 209, 217, 225), `attr2 = 0x0EC0`-family with tile
  index bits 0-7 = 0xC0, 0xC1, 0xC2, 0xC3, 0xC4 for the five chars of "Akari" - consecutive
  tile numbers, one per character, i.e. the drawer maps char position -> tile index with
  stride 1 and never splits a char.
- 8x8 square objects, no flip; the x field advances 8px per char: **8px half-width pitch**,
  identical advance to the record printer's half-width table. Pixel check on
  `work/gfx/p194/panel/scratch_gba_f041000.png`: ink rows y71-77, one ink run per 8px cell,
  glyph cap height 7px.
- Vision (`work/gfx/p194/namerow_8x.png`, 8x zoom of x176-240 y64-96 of the f41000 shot):
  the row reads "Akari" in uniform 8px cells - the 'A' carries 1-2px side bearing inside its
  cell, and the row below ("PRISONERS") is the panel's 5px stat font at dense 5px pitch.
  The "wide pitch" reading is bearing contrast against those 5px labels, not a 16px stride:
  there is no 16px cell anywhere in the row (five chars occupy x193-232 = 5 x 8px).

Tile-art location stays open, and does not affect the stride/mode answer: a full-image mask
scan of `work/gfx/p194/vramfull_41000.bin` for the on-screen 'A' mask under rules
`nib == k`, `nib >= k`, `nib != 0`, 8bpp `byte == k`, and a per-halfword-byteswapped dump
variant, offsets 0..0x20000 at steps 32 and 64, returned zero hits
(`work/gfx/p194/maskscan.py`). The on-screen ink is palette white; the object palette field
as encoded (`0x0EC0`) does not decode to a block containing it, so the object palette/base
field decode is unresolved together with the art offset. Ledgered, not guessed.

No poke was needed on this surface and no patch touches it: the pass-165 limitation (e)
(8-char name clips mid-glyph at the panel name row) stands on its old evidence, unchanged.

### Surface B - name_warn banner: baked marquee art at ~6px/char; the EN/JP break is the gate, not the pitch

Pitch measurement (probe `work/gfx/p194/bannerpitch.py`, band y24-44):

- EN banner, poke-run shot `work/gfx/p194/poke/scratch_gba_f008400.png` (how the shot was
  obtained: see gate pin below): word groups (26-36) (44-66) (74-90) (98-120) (128-168) for
  "NO / NAME / HAS / BEEN / ENTERED" - per-char advance 5.5-5.9px, cap height 7px (rows
  y30-36). Vision: "NO NAME HAS BEEN ENTERED" in yellow on the grey marquee band.
- JP banner, `work/gfx/p194/jpwarn/scratch_jp_gba_f008400.png` (JP base ROM, same route):
  one 139px group (x24-162) for 13 full-width chars, ~11px/char ink in 16px-class cells.
  Vision: red "名前が入力されていません".
- So the EN banner art is **narrower** than the panel row (~6px vs 8px advance), and both are
  narrower than JP's full-width banner. The banner is baked marquee tile art (pass-23), not
  the name-row OBJ row: it has its own art and its own advance; there is no shared stride
  register between the two surfaces to pin.

The divergence that does exist on this surface - and why the route never showed the banner
on the EN build until now - is the OK gate:

- OK handler calls validator `0x0801ADA4` on the slot buffer at `0x0200B154` (slot object
  `0x0200B144`, buffer at +0x10): returns "empty" if byte 0 is 0x00 (early break) or if all
  of bytes 0..7 are 0x00/0x20; "content" otherwise. Content -> buzzer + state 7 (commit,
  scene exits); empty -> state 2 (warning banner).
- The pass-190 ascii hook rewrote the validator's scan: JP bytes `02 32` / `81 28` /
  `48 78 40 28 f3 d0` (stride-2 scan, 0x81 full-width lead treated as empty-ish) vs EN
  `01 32` / `20 28` / `f5 e7` (stride-1, skip set {0x00, 0x20}). It also nopped the second
  erase-slot store at `0x0801AD74` (JP `51 70` = `strb r1,[r2]`; EN `00 00`).
- Consequence, measured: WRAM dump `work/gfx/p194/wram_7600.bin` at f7600 (route
  `name_warn`: type two chars, erase both): buffer = `20 20 81 40 81 40 81 40`. The EN
  stride-1 validator skips the two 0x20 then reads 0x81 at +2 as content -> commit. JP's
  stride-2/0x81-skip semantics read the same family of leftovers as empty -> warn.
  JP parity fact: JP base on the same route shows the banner (vision quote above); EN base
  at f8400 shows the bedroom (vision: `work/gfx/p194/warn/scratch_gba_f008400.png`,
  bedroom = committed deleted name).
- Gate reachability proven by poke, before any code patch: u32 `0x20202020` into
  `0x0200B154` at f7100 and `0x0200B158` at f7101 (all bytes 0x20 -> validator empty) on
  `scratch.gba` with the untouched route -> banner on screen at f8400
  (`work/gfx/p194/poke/scratch_gba_f008400.png`, vision quote above). The banner surface is
  therefore reachable on EN; only the gate classification was wrong.

### Fix candidate (staged, proven on scratch, not in patches/)

`work/gfx/p194/candidate_erase_zero.tsv` - one instruction: offset 109940 (`0x0801AD74`),
`0000` -> `5170` (restore `strb r1,[r2]`). The EN pool literal at `0x0801AA9C` is `0x2000`
(pass-190), so the restored store writes 0x00 into the deleted slot; byte 0 of the buffer
then becomes 0x00 after an erase and the validator's early-empty break fires exactly the
way JP warns. Proven on `work/gfx/p194/scratch_fix.gba` (scratch copy + the one TSV row):

- `name_warn` route f8400: banner on screen, vision
  (`work/gfx/p194/fix/warn/scratch_fix_gba_f008400.png`: "NO NAME HAS BEEN ENTERED").
- Regression guard, `work/gfx/p194/confirm_ascii.txt` (type two chars, no erase, OK)
  f8600: bedroom = commit intact, vision
  (`work/gfx/p194/fix/confirm/scratch_fix_gba_f008600.png`). The patch touches only the
  erase path; typed-name commit is untouched.

Dead lead ledgered: `work/gfx/p194/candidate_gate_restore.tsv` (revert the whole
`0x0801AD68-0x0801ADDE` erase-normalize + validator span to JP bytes) - measured on
`work/gfx/p194/scratch_gate.gba`: the warn route **commits** (bedroom at f8400, vision
`work/gfx/p194/gate/warn/scratch_gate_gba_f008400.png`) because JP's stride-2/0x81-skip
scan reads the EN stride-1 ASCII leftovers (0x20 0x20 at +0) as content. Restoring JP gate
semantics does not restore JP warning behavior once the writer is stride-1; the zero-store
candidate is the correct seam.

### Probe scripts and artifacts (work/gfx/p194/)

- `maskscan.py` - tile-art mask scan over a vramfull dump (rules nib==k / nib>=k / 8bpp /
  byteswapped); zero-hit ledger for Surface A art.
- `bannerpitch.py` - column-ink grouping for banner glyph advance.
- Earlier p194 probes kept: `crop.py`, `find_mask.py`, `oamdec.py`, `pitch.py`, `tilecmp.py`,
  `vrammap.py`; p191 tooling reused for VRAM windows (`work/gfx/p191/vram_step.py`,
  `render_tiles.py`).
- `confirm_ascii.txt` - regression route (type two chars, OK).
- Scratch copies: `scratch.gba` (build copy), `scratch_jp.gba`, `scratch_gate.gba`,
  `scratch_fix.gba`. Dumps: `oam_41000.bin`, `wram_7600.bin`, `vramfull_41000.bin`,
  `pal_41000.bin`. Shots: `panel/`, `warn/`, `jpwarn/`, `poke/`, `gate/`, `fix/`,
  plus zooms `namerow_8x.png`, `panel_name*_8x.png`, tile mosaics `mt_*.png`.

### Not done / open

- Surface A tile-art offset and the object palette/base field decode (scan ledger above).
- The candidate is staged, not built: per contract nothing under patches/ was touched and
  build.py was not run; status.md §Next is untouched per contract and still carries the
  U4 queued line - this entry retires its pitch premise and hands the gate fix to the next
  slice.