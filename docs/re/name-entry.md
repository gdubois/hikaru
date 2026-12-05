# Name entry (`gfx.name.keypad`, ruling-36 boot) - shipped by pass 70

Mechanism found and the boot patch landed data-only on `work/qa/p69/p2.gba`. Screens: route
`work/qa/p69/r_type2.txt` (same boot keys as `tools/routes/name_entry.txt`), name-entry scene init
at f4568, first typed char f4850. JP base for every comparison in this file: `work/qa/p69/p1.gba`
(byte-identical to `rom/Hikaru no Go (Japan).gba`).

## Mechanism (disassembly + `tools/shared/tools/ramwp.py` watchpoints, pass 69)

- The keypad is a global state object in EWRAM at `0x0200B144` — not the scene block: u32 `+0`
  state machine, u32 `+4` script handle, u16 `+8` frame counter, bytes `+0xC` mode (0 hiragana,
  1 katakana, 2 alnum), `+0xD` cursor col (0..13), `+0xE` cursor row (0..5), `+0xF` name slot
  (0..3). The typed name is the four BE-SJIS pairs at `+0x10` = `0x0200B154`.
- The inserted character comes from one function: `0x081AD4C` = `char = BE16(table[mode] + 2*code)`
  with `code = row*15 + col`, called at `0x081AC14` with `mode = obj+0xC` (read at `0x081AC08`);
  the char is written by `0x081AD68` into `obj+0x10 + 2*slot`, then pushed to the script
  (`bl 0x21648`) — the copy seen at `0x060DD4` into `0x0200DFF8` is that string.
- `table` = three row pointers at `0x08145190`: `0x080682C4` hiragana, `0x080681F0` katakana,
  `0x0806811C` alnum (row0 = `A B C D E F G | a b c d e f`, so SJIS `0x8260` renders `A`). All three
  grids use the same 14x6 cell codes. The table's only reference in ROM is the literal pool of
  `0x081AD4C` (`0x01AD64`), and each row is referenced only by its slot — the keypad is the sole
  consumer, so editing it is surgical.
- Mode is chosen by the object's own cursor-cell map at `0x081ABE4` (cursor code `0x52` → 0,
  `0x54` → 1, everything else → 2; the four buttons sit at row 5, cols 7/9/11/13) and by the
  cycle at `0x081AAB0`. It is stored only at `0x081AC04`/`0x081AAB2`.
- Scene-block **field array** base = scene block + 0x208 = `0x0200D1D0`; field n is a u16 at
  `0x0200D1D0 + 2n`. Every frame the object pushes mirrors into it (`0x081AD02-0x081AD1E` →
  `bl 0x08022CB8`): field0 = obj+0, field1 = cursor code, field2 = slot (obj+0xF), field3 = 1 while
  the cursor is inside the main grid (computed at `0x081AD22`), field4 = mode (obj+0xC).
- Script ops (handler table `0x08022074`, handler = table[op_byte - 0x11], pass-68's indexing model
  confirmed, its per-op reading was not):
  - `40000000 <ptr>` — set the panel art slot (`0x02005234`) to `<ptr>`.
  - `F7cc<nn>` — switch: count = low u16, selector = field[byte2]; PC = table[field] when
    field < count (field < 0 ends the stream). `F7040003` switches on field[4] = **mode**;
    `F7030002` on field[3] = cursor region (grid cursor art `0x082CEA18` vs button cursor
    `0x082CEA2C`).
  - `F8ii<sub>` — **wait** on field[low u16] vs the following word, five compare forms in byte2
    (`0` fail-if-equal, `1` pass-if-equal, then >, <, bit-test). Body0's `F8010004 00000000` is
    "wait until mode == 0", not a mode store — nothing in the script ever writes the mode.
  - `FC..` — conditional jump: compare field[byte0] against the following word (same five forms,
    sub-op in byte2), pass → PC = the word at PC+8. It is not a key-arm/wait.
- Boot stream `0x082CEAB0` = `[40000000 082CE970, F0000000]`, then `F7040003` at `0x082CEABC`
  with bodies `0x082CEACC` (mode 0, art `0x082CE980`), `0x082CEAE4` (mode 1, `0x082CE990`),
  `0x082CEAFC` (mode 2, `0x082CE9A0`); each body = art operand, the mode wait, `F5000000` back to
  the switch. Art records are single-pair: kana grid `083403C4/083E3324`, katakana
  `08340884/083E6274`, A-Z `08340D44/083E9044`, all on ramp `0x08325940`.

## The patch (data-only, 5 changed bytes)

`work/qa/p69/p36.tsv` → `python3 tools/applypoke.py "rom/Hikaru no Go (Japan).gba" work/qa/p69/p36.tsv work/qa/p69/p2.gba`

| rom off | old | new | effect |
| --- | --- | --- | --- |
| `0x145190` | `c4820608` | `1c810608` | keypad row table slot 0 (mode 0) → alnum row `0x0806811C` |
| `0x145194` | `f0810608` | `1c810608` | slot 1 (mode 1) → alnum row (slot 2 already was) |
| `0x2CEAD0` | `80e92c08` | `a0e92c08` | body0 art operand → A-Z grid record `0x082CE9A0` |
| `0x2CEAE8` | `90e92c08` | `a0e92c08` | body1 art operand → A-Z grid record |

Boot then runs body0: mode is 0 (obj+0.C is zeroed at `0x01A8F4`), the wait passes, the art is the
A-Z grid and every cell reads the alnum row — typing is latin. All three modes now type latin and
all three draw the A-Z grid, so the kana grids and kana characters are unreachable: after the patch
`0x080682C4`, `0x080681F0`, `0x082CE980`, `0x082CE990` have **zero** references in the ROM (counted
by literal scan). No free space, no code hook, no `bl`.

## Proof (cold runs, `tools/mgba_run.py --shot`/`--ramdump`)

- Boot art: `work/qa/p69/p2/p2_gba_f004600.png` — A-Z grid, empty name box.
- Boot typing: `work/qa/p69/p2/p2_gba_f005300.png` shows `AA` in the composer;
  `0x0200B154` holds `82 60 82 60 82 60 81 40` (`p2_name5300.bin`) where JP holds
  `82 a0 82 a0 82 a0 81 40` = あああ (`p1_name5300.bin`, shot `p1/p1_gba_f005300.png`).
- Kana button, real press: route `work/qa/p69/r_kana2.txt` with
  `--poke 6000:0x0200B150:0x00050900` (cursor parked on row5 col9 = code `0x54`), then an A press —
  the object sets mode 1 itself at `0x081AC04`. JP (`p1kana2/`): kana grid art, name bytes
  `83 7a 82 a0` (カ + あ). Patched (`p2kana2/`): A-Z grid art, name bytes `82 82 82 60` (b, A);
  shots f6900 and f7480 of both runs, whole-WRAM dumps `*kana2_w.bin`.
- The latin name is accepted downstream: pressing 決定 on the patched ROM completes the scene into
  the shop dialog (`p2btn/p2_gba_f008465.png`).

## Ruling 36 art: plates dropped, confirm cell lettered (passes 71 + 75 + 76)

`patches/gfx_platedrop.tsv` (painter `tools/gfx_platedrop.py`) blanks the three dead-cell label tiles
on the LIVE A-Z row art, and pass
75 replaced the confirm cell's JP 決定 with `OK`: house 5x7 scaled 2x = 22x14 px at
x213-234 / y145-158, ink idx 15, the eight tiles blanked to their face (idx 0) first.

The live row art is the HG-04 record at `0x3E9044`, payload grid `0x3E9054 + 0x20k`.
Swept on that grid every 0x20 window maps exactly ONE 8x8 cell
(`work/qa/p75/sweepA.log`, 51 windows at f4600): y144-151 runs `0x3E9674`(x0) →
`0x3E9314`(x232) with address descending as x ascends, y152-159 runs `0x3E92F4` →
`0x3E9074`. The 決定 glyph is `0x3E9374/54/34/14` (x208/216/224/232, y144-151) +
`0x3E90D4/B4/94/74` (same x, y152-159) - eight single-drawn tiles, so the English
label was always a plain tile edit; no engine art swap was needed.

Pass 71's "the 決定 tiles are double-drawn (glyph at y144-151 AND y148-155), so tile
lettering ghosts" (`work/qa/p71/ok_cell.png`) was a sweep artefact: its windows ran at
`0x3E9040 + 0x20k`, i.e. `0x14` off the payload grid, so each window straddled two
tiles and each lettered half lit up in two cells - the same shape pass 12 measured on
the *kana-mode* record, whose grid really is `addr % 32 == 0x14`
(`docs/re/graphics.md` §"Name-entry mode buttons (pass 12)"). Pass 71 inherited that
note onto the wrong record. Repointing the body art operand 0x083E9044→0x083E3324
(pass-70-lettered setA) still draws at the wrong anchor (cand6/7): the body record
carries the position.

The panel outlines survive every sweep tried (0x2CE900-0x2D1000, 0x3E0000-0x3EA000,
0x354000-0x354600, 0x68000-0x69400) - engine-drawn furniture, unchanged since pass 71.

**Resolved (pass 76).** The half-blanked look was pass 71's windows running off the art's real grids.
`LABELS` now holds the 21 label tiles on the payload grid (`0x3E9054 + 0x20k`): `0x3E90F4, 0x3E9114,
0x3E9134, 0x3E9154, 0x3E9174, 0x3E9194, 0x3E91B4, 0x3E91D4, 0x3E91F4` (y152-159) and
`0x3E9394 … 0x3E94D4` (y144-151). Some of those tiles repeat inside the dead span (one tile paints up
to 136 px of band), so a blank covers several dead cells at once; kept cells are outside the list.
The plate **dividers** are not in that record - they are 8bpp chrome in the record `0x3DA054` (blocks
`0x3DA064 + 0x40k` = windows at `0x3DA054 + 0x20k`; one block spreads 64 px of band across x104-240 at
two y-bands, map: `work/qa/p76/chrome.log`) and the same blocks feed the kept confirm cell, so blanking
them would cut the live row's dividers too. Pass 76 therefore **deletes** pass 71's `CHROME` list: the
labels drop to their plate face, the dividers stay chrome, the plates read flat grey like the JP dead
plates (`work/qa/p76/panel_new.png` vs `work/qa/shots/name_entry_jp.png`).

Proof (pass 75): `work/qa/p75/ok_row.png` (f4600), `ok_pair.png` (f5300 warn, and the
cursor parked on the cell by `--poke 6000:0x0200B150:0x00050d00` at f6400 - the yellow
cursor box crosses the label's bottom row but `OK` stays readable), battery rows
`name_entry` DIFF 11845 px / `name_warn` DIFF 11323 px against the `8b40f361` run -
both move by design (plate drop + label).

## Keypad navigation: dead buttons unselectable + row clamp (nameentry_keys.tsv)

`patches/nameentry_keys.tsv` (4 in-place code bytes, no hook) makes the three dead mode buttons
(row 5, cols 7/9/11) impossible to select and keeps the OK/confirm cell (col 13) reachable:

- **Snap** (`0x1ABC0`/`0x1ABCA`): ejects dead cols 7-12 back to col 6 and preserves col 13 (OK).
  Shipped shape: one backward `bls` (real offset, like the gate's) + one `b`, **no nops, no
  `#0` branches** - the freeze hazard below is why.
- **RIGHT handler** (`0x1AAD4` `bls`→`blt`, `0x1AAE0` `adds r0,r2,#2`→`movs r0,#13`): at col 6 the
  cursor now falls into the button region and jumps straight to OK (col 13), skipping the dead
  cells, instead of stepping col 6→7.
- **Row clamp** (this session's fix): the snap's row bound was unclamped, so a cursor pushed to
  row 6 (off-grid) stuck there. Clamped to `row <= 5`; the cursor now settles at row 5.

### Row-5 gating verified (disassembly, base vs build at `0x1AAC0-0x1AB12`)

The col 6→13 jump is gated by the row check at `0x1AAD8` (`cmp r0,#4 / bls 0x1aae6`): rows 0-4
(the letter grid) take the normal `col+=1` path, so the grid is intact. Only row 5 (the button
row) runs the button-region logic — col 6-12 → 13, col 13 → buzzer. The `bls`→`blt` change only
moves the col-6 boundary; it does not widen the jump to the letter rows.

### mGBA freeze hazard: `beq #0` + nop fill (bisect-proven, 2026-12-05)

An earlier rewrite of the snap padded the dead row block with `0x00bf` nops and a `beq #0`
sentinel. On that build mGBA froze mid-game on the name-entry path: the frame counter stops
ticking and the watchpoint on the name buffer storms at `0x1abce` (the nop region). A bisect
over the name-entry commits exonerated the RIGHT-handler patch; the snap shape was the trigger.
The shipped form uses real branch offsets only (the gate at `0x1AAD8` already proves backward
`bls` with real offsets executes fine), capstone-verified against the patched ROM.

### Eject proof (route `tools/routes/namekey_eject.txt`, cold build)

Counter dump around the LEFT press (`ramwp.py --addr 0x0200B14C --type change` + per-frame
dumps of `0x0200B144`): f6510-6518 col=13; **f6520 col=6** (the handler writes 12, the gate +
snap eject to 6 in the same frame); f6526-6560 col 6→5→4 at the auto-repeat cadence. Dead cols
7-12 are never rested on, the death counter keeps ticking (no freeze), 2094 watchpoint hits all
legitimate.

### Proof (cold `mgba_run.py` on the build, route `freeplay_side` to f14000)

- Cursor state at f14000 identical on base and build: col=13, **row=5**, slot=2, mode=0. The
  row-clamp fix holds (was stuck at row 6 before).
- The build types `AA` (`0x0200B154` = `82 60 82 60 81 40 81 40`); the base types ああ.
- Note: `tools/routes/freeplay_side.txt` is calibrated for the **base JP ROM** (its own header
  says so); it reaching the board on the base but not on the build is route calibration, not a
  regression from the keypad patch. The build's name entry is functional (types, cursor moves).

## Corrections to pass 68 (do not re-derive)

- `F8010004 <v>` with v != 0 is not an interpreter hang: it is an unsatisfiable *wait* (mode is 0
  at boot), so the scene stream never finishes setting up → black screen. p8/p11/p19 died that way.
- Poking `0x0200D1D8`/`0x0200D1D6` can never work: they are mirrors, rewritten from `0x0200B150`
  every frame. The composer glyph source is the `0x08145190` row table, selected by the *object*
  byte `0x0200B150`, not by any scene-block field.
- `0x0200D1D6` is not a panel id; it is "cursor inside the grid". `0x0200D1D4` is the name slot.
  There is no "mode pair".
- The `F704` slot swap crashing (scratch2) came from the same misreading: the switch indexes its
  table by the field value, so reordering the bodies does not change selection.
- The "no SJIS keypad table in ROM" result was a byte-order miss: the keypad rows are big-endian
  SJIS pairs, in `0x0806811C-0x0806839C`.
- "The keypad is the sole consumer" holds for the ROW ADDRESSES but not for the ROW TABLE: the
  player-name display resolves its glyphs through the same `0x08145190` table, so with slots 0/1
  pointed at the alnum row an old save with a kana name renders the grid-aligned latin letters of
  those code positions (`ああ` @`0x0200B154` -> `ＡＡ`, proven on `crt_record.txt` f9500,
  `work/qa/p70/`): the record screens' and link plate's battery diffs (+246 px) are that, not
  chrome fallout. Accept it (ruling 36 rips kana out; RENAME fixes a save) or split the tables in
  engine code - do not re-open it as a gfx bug.

## Probes

`tools/shared/tools/ramwp.py` did everything: `--range 0x0200B150:4:4 --type change` traces the
keypad object, `--dump FRAME:ADDR:LEN` reads it at any frame, `--poke FRAME:ADDR:VAL` parks the
cursor. `tools/nameentry_probe.py` (scene-block store tracer, interpreter chain logger) was not
needed once the object was named; `tools/disasm.py --xref` found the single table reference.
Note `mgba_run.py --dump` has no frame selector (it dumps at the end of the run) — use `--ramdump
FRAME:REGION` or `ramwp.py --dump`.
