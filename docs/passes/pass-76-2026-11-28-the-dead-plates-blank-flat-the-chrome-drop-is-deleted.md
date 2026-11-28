## Pass 76 (2026-11-28): the dead plates blank flat; the chrome drop is deleted

### Scope
Close Resume-here item 2: the three dead name-keypad plates read half-blanked (light band plus stray
dashes at x112-205 / y128-143). One art slice, engine untouched.

### The chrome map: why the dividers cannot be dropped
`tools/sentinel.py --step 0x40` over the button row on the pre-plate-drop ROM (`work/qa/p75/pre_pd.gba`,
route `name_entry.txt` f4600) covers the 4bpp label record *and* the 8bpp chrome above it:
`--from 0x3E25C4 --to 0x3E3324` = 54 windows, 5 boots, 25 on screen (`work/qa/p76/chrome.log`).
The chrome blocks sit at `0x3DA064 + 0x40k` (windows `0x3DA054 + 0x20k`) and one block paints **64 px of
band across x104-240** at two y-bands: `0x3E2C04/24/84/C4/E4/F4/2C4/364/384/3A4/3C4/14/5C4` etc.
So the plate dividers are shared chrome - the same blocks feed the kept confirm cell. Blanking the dead
cells' chrome would cut dividers out of the live row; there is no window that isolates them.
The streak in the shipped row was never chrome damage: pass 71's `CHROME` windows ran off that block
grid (half of each touched block's tiles), which is what left the light band + stray dashes.

### The fix: `LABELS` on the record grid, `CHROME` deleted
`tools/gfx_platedrop.py`: 21 label windows on the HG-04 payload grid (`0x3E9054 + 0x20k`, header
`0x3E9044 + 16`) - `0x3E90F4-0x3E91F4` step 0x20 (9, screen y152-159) and `0x3E9394-0x3E94D4` step 0x20
(12, y144-151) - plus the 8 confirm-cell tiles. The `CHROME` list is gone; the plate dividers and the
panel outlines are left as engine furniture. Regenerated `patches/gfx_platedrop.tsv`: **443 B / 114
runs** (was 1,020 B / 161). Tiles repeat inside the dead span, so a blanked tile covers several dead
cells; kept cells are outside the list.

### Proofs
- `tools/mgba_run.py "build/Hikaru no Go (English).gba" --frames 6600 --route tools/routes/name_entry.txt
  --shot 4600,6400 --poke 6000:0x0200B150:0x00050d00 --shot-out work/qa/p76`:
  `panel_new.png` (crop 96,96,240,168, zoom 3) - the three plates read flat grey like the JP dead plates,
  dividers and outlines intact; `row_cursor.png` - the parked cursor on `OK`, label still legible.
- Full battery on `97a21210`: 19 rows green, `name_entry` DIFF 11312 (was 11845), `name_warn` 10790
  (was 11323); every other row byte-equal to the `bc0fc1de` run. `tools/smoke.py` clean.
- `tests/test_gfx_platedrop.py` +2 gates: every `LABELS`/`CONFIRM` window sits on the payload grid
  (`off % 0x20 == 0x3E9054 % 0x20`) - the class of pass-71 bug - and after the table applies each label
  window is uniform to its face index. 5 pass.
- Text index `gfx.namebuttons`: ranges -> `0x3E9074+0x480`, notes record the divider map.

### Release
Addendum rebuilt from this build: `dist/hikago_en_gfx_addendum.bps` **69,406 B**, self-verified; base
rebuilt at `work/qa/addendum/v03.gba` (sha1 `6fa52f27…`), `bps.py apply` round-trip reproduces
`97a21210…`. The GitHub release asset still carries the pass-74 bytes - re-uploading is the user's call.

### Docs
`docs/re/name-entry.md` §Ruling 36 art: Open -> Resolved with the chrome map; heading now
71+75+76. `docs/skill-gotchas.md` sweep-grid entry extended: check tile *sharing* before blanking.
`docs/status.md`: build sha1, battery line, ruling-36 note + in-progress line, item 2 closed (the list
is now link dialog / Game 2 / softlock report).
