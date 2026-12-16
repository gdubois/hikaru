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

## Doubling the entry limit - verdict (2026-12-11; fix lands post-0.7.9 with the small-glyph patch)

**The limit is 4 full-width characters, enforced in code - no ROM byte carries it.** Keypad
scene window `0x01AA00-0x01AF6E`, object base `r5 = 0x0200B144`:

- **Buffer** = `obj+0x10` = `0x0200B154`: 4 SJIS pairs (`0x154-0x15B`), empty slots hold the
  blank filler `0x8140`. Writer `0x01AD68` (r0=buffer, r1=char, r2=pos) stores the pair at
  `buffer+pos*2`, then pads every earlier slot whose high byte is zero with `81 40`
  (`0x01AD76-0x01AD98`, bound `pos*2` - adapts to any new cap by itself).
- **Write head** = byte `obj+0xF` = `0x0200B153`. Cursor logic `0x01AC80-0x01AC96` increments
  it only while `<= 3`; at 4 the grid cursor jumps to the button row. Delete (`0x01AA72`)
  decrements and refills with `0x8140` (literal at `0x01AA9C`).
- **Validator** `0x01ADA4` scans exactly offsets 0-7 (4 cells: `cmp r2,#7; bgt`), flags any
  non-filler pair; caller `0x01ACB8` gates OK on the flag.

**Naive doubling to 8 collides.** 8 cells = 16 bytes -> `0x154-0x163`. `0x0200B160` is a live
scene object, not scratch: setup `0x01ADD0` clears `0x160`+ before use, the scene reads state
words at its `+0/+4` and grid data at `+0xC-+0x14`, and teardown `0x01AE3C` frees 15
sub-object pointers at `+0xA0` (x3) and `+0xAC` (x12). An 8th character would clobber `+0/+4`.

**Options, in cost order:**
1. **6 chars, no relocation** - if `0x15C-0x15F` is truly dead (between buffer and object; the
   validator never scans it, the pad loop never reaches it, the cursor logic never writes it -
   inferred from this disassembly window only). Confirm first with a `ramwp.py` watch on
   `0x0200B15C:4` across a full entry tour. Changes: pos cap `0x01AC82` `cmp #3`->`cmp #5` and
   `0x01AC84` `cmp #4`->`cmp #6`; validator `0x01ADB0` `cmp #7`->`cmp #0xB`. Writer/pad adapt.
2. **8 chars = engine patch** - relocate the buffer to a scanned-free 16-byte EWRAM home
   (`docs/re/free-regions.md` carries no 0x0200 liveness map near `0x0200B154`; a runtime
   write-trace scan comes first), then rewire every base site - all `r5+0x10` relative today:
   `0x01AA7C` (delete), `0x01AC1A` (write), `0x01ACB8` (validate), `0x01AA8A`/`0x01AC26`
   (display update via `0x21648`), plus out-of-window consumers of the buffer (the
   record/scorecard name display - pass 70 showed it resolves the same contents through the
   `0x08145190` row table). Plus the pos cap and validator bound as in (1).
3. **Display geometry** - the name field measures ~139 px (passes 98/100) and pass 98 sized it
   for 6 full-width cells while entry is provably 4; settle what the display actually reads
   (4 slots, or 6 incl. `0x15C-0x15F`) in the glyph pass. With half-width (small-glyph)
   rendering the doubled name likely fits the existing field - doubling and the glyph patch
   want to land together.

### pass 148: the half-width stride-1 route is REOPENED - the "writer livelock" was a nop-encoding artifact
Pass 143/144 parked the stride-1 (half-width, 8 chars = 8 bytes = the existing `0x154-0x15B`
buffer, no relocation) set behind a runtime freeze: "the writer body's three stores are
load-bearing; nopping any livelocks". Pass 148 traced the freeze at register level
(`docs/passes/pass-148-*.md`) and falsified that:

- The freeze cycle is `0x0801AD74 -> 0x0801AD76 -> 0x00000008 -> 0x000001A8 -> repeat`
  under the shimmed mGBA: the step at the pc AFTER an executed `0xBF00` (nop) performs an
  environment-level transfer through pc 0x8/0x1A8 and resumes at the nop, so the writer
  tail and the handler tail (composer bl, `state=5` str at `0x01AC36`) never run and the
  op case `0x0801759A` re-enters the state-4 handler every frame budget.
- Control: same route, lo-store removed but filler = `0x0000` (movs r0,r0) or `0x2100`
  (movs r0,#0) instead of `0xBF00`: writer completes, composer runs, onset clean. Moving
  the nop to `0x01AD76` (store kept) reproduces the freeze => address-independent.
  **The trigger is the executed halfword `0xBF00`, not the removed store and not geometry.**
  Every pass-143/144 bisect verdict carrying a nop edit is void; never encode filler as
  `0xBF00` in pokes under the shimmed mGBA (use `0x0000`/`0x2000`-class real instructions).
- Composer NUL-termination (lead 2) SOLVED by pinning: watchpoint `0x0200B158:8` over a
  full type+confirm tour shows the writer's hi-store is the only writer near the buffer;
  `0x0200B15C-0x0200B15F` has NO owner and the buffer is never initialized by the game
  (empty-name render already relies on boot-zero bytes). An 8-byte half-width buffer is
  therefore NUL-terminated at `0x15C` for free - no cap edit, no code cave.
- The complete stride-1 edit set (writer stride-1 + blank 0x20, cap `cmp #3`->`cmp #7` /
  `cmp #4`->`cmp #8`, validator stride-1, delete literal `0x2000`, row-table in-place
  ASCII conversion per the pass-141 proposal) is specified byte-for-byte in the pass-148
  doc.
- Landing attempt 2 (`scr_s1b.gba` = edit set + normal-cell gate `0x1AA4E` #3->#7):
  live typing fills the buffer with single hi bytes up to **5 chars** with slot incrementing
  through the edited gate - writer geometry, gate and slot-increment are LIVE and correct.
  Presses >= 6 then die silently: state-2 consumes a non-zero queued type-2 op (`0x1AA0A`)
  while every physical-level query `bl 0x930C` reads 0 at the consumption frame, so all
  six bit branches fall through (the B deletes never fire either). Hold/interval widening
  (20/60 frames, gaps 100-400) changes nothing: the op-consumption latency is on the queue
  producer side, not decoded yet.
- Poked-entry commit (buf = 8 ASCII bytes + slot=8 + cursor (5,7) poked in idle state-2;
  OK cell = code 0x52/0x54/0x56 = (5,7)/(5,9)/(5,11), code 0x58 = (5,13) is only the
  settle cell; dispatch table `0x0801A9A8`: state 3 = `0x1ABE4`, state 6 = `0x1ACB6`
  validator+commit, state 7 = `0x1ACD8`) does NOT work: with a non-SJIS byte in the buffer
  and slot >= 1 (tested 5-8), the scene op stream stops calling the keypad dispatch
  entirely (zero dispatch hits in `probe_freeze.py`; tick frozen; scene keeps drawing the
  grid from the poked cursor), so poked state words 3/6 never run their handlers. Live-
  typed hi-byte buffers keep dispatch alive at slot=5, so the op-stream phase condition is
  content-sensitive. That condition lives in the bytecode interpreter (IWRAM op stream
  ~`0x03001000`, case `0x0801759A`), outside the keypad window.
- Remaining job for the next pass (named in the pass-148 doc): trace the interpreter op
  stream with/without the buf+slot pokes and at the dead-press frame to name (a) the branch
  that skips the keypad-dispatch op on non-SJIS buffer content and (b) the type-2 event
  producer latency; then the 8-char type+confirm+shots land.

### Save side carries no cap either (pass-134 disassembly + save hexdumps, 2026-12-11)

The name leaves the keypad as a NUL-terminated string written into the save block at offset
`0x2A0` by a strcpy-class routine (`0x60D10`: word-chase copy until NUL, **no internal cap**).
Measured fields (`work/gfx/p92/sav/`):

| save | `0x2A0` bytes | reads as |
| --- | --- | --- |
| `type4.sav` (4 kana typed) | `82 a0 82 a0 82 a0 82 a0 00` | 4 BE-SJIS pairs + NUL |
| `win1.sav` | `82 a0 00 40 81 40 81 40 00` | あ + filler pairs + NUL |
| `longname2.sav` (hand-injected) | `41 6b 69 72 61 20 54 6f 75 79 61 00` | "Akira Touya" + NUL, **12 bytes** |

`longname2` loads on the record route, so the field carries **at least 12 bytes** before the next
field. The 4-pair shape is the *input buffer's* contents, not a save-side limit. The limit lives
entirely in the keypad object: pos cap + validator + the `0x8140` filler.

### The half-width route needs no relocation - it is the answer

8 half-width chars = 8 bytes = the existing `0x154-0x15B` buffer **exactly** (4 pairs today are
the same 8 bytes). The save writes 8 chars + NUL = 9 bytes, inside the proven ≥12-byte field. The
record-row printer already renders half-width: bit2 of object `+0x1a` selects a stride-32 glyph
table at `0x0806CF7C` vs the stride-128 full-width table (`docs/re/kifu-name.md`, `0x28bc0` /
`0x28bfa`). So **doubling and the small-glyph patch want to land together and the buffer never
moves** - option 2's relocation is only for full-width.

The format change is pairs -> bytes. Patch surface (all in the keypad window unless noted):

- **pos cap** `0x01AC82`/`0x01AC84`: `<=3`/`<=4` -> `<=7`/`<=8`, byte-wise (today pair-wise).
- **validator** `0x01ADA4`: the scan range is *unchanged* - it already walks offsets 0-7 (8
  bytes = 4 pairs today, 8 half-width chars tomorrow); only the filler test changes
  (`0x8140` pair -> half-width blank). (Contrast option 1's 6 full-width pairs, which extends the
  range to `cmp #0xB`.)
- **writer** `0x01AD68`: 1 byte/char, not a pair; the earlier-slot pad loop (`0x01AD76-0x01AD98`)
  refills with the half-width blank.
- **filler literal** `0x01AA9C` (`0x8140`) -> a half-width blank byte.
- **row table** `0x08145190` (sole consumer = keypad, name-entry.md): needs half-width rows for
  the input grid - the glyph patch's half-width set is the source.
- **display**: the composer (`0x21648` -> `0x25494`) and the record row must render half-width -
  the record printer's bit2 is the precedent; the glyph patch owns this.
- **load-side seed copy**: whatever copies SRAM `0x2A0` -> buffer `0x154` at scene init and caps
  at 4 pairs (the "truncate to four pairs" copy) must read 8 bytes, not 4 pairs.

**The full-width route stays blocked** (option 2): 16 bytes overruns `0x160` (relocation), the
save needs 17 bytes (past the proven 12-byte floor; the next field's offset is unmeasured), and
the entry composer is 4 cells wide, so 88 px of full-width glyphs would not fit the field even if
the buffer moved. Not worth it while half-width fits.

**Open items for the implementation pass (post-0.7.9, lands with the glyph patch):**

- The load-side seed-copy site (pins the "truncate to four pairs" cap): watch `0x0200B154` with
  `ramwp.py --range 0x0200B154:8 --type change` across a save-load boot.
- The save-field boundary past `0x2AC` (which field follows the name) - only the full-width route
  needs it; half-width needs 9 bytes and ≥12 are proven.
- Whether the composer display object renders half-width automatically once the glyph patch's
  scale flag is set, or needs its own bit2 wiring (record printer is the precedent to copy).

## pass 141 concretized the row-table item - proposal, NOT landed (2026-12-12; parked 2026-12-13)

The "row table needs half-width rows" item above is concretized as an **in-place conversion**,
not new rows: a stage rewriting
all 105 cells of the alnum row `0x0806811C` (7 rows x 15 cols, BE16) from full-width SJIS to
the ASCII value of the letter the cell shows. The stage TSV and its `build.py` wiring were
drafted but **not landed**: the catalogue carries the item as the open target `nameentry.8char`
(range 0x6811C+0xD2) until the entry-limit cap work (GuardTrace probes) lands alongside it.
The display mechanics below were proven on the live game before the park.

Ruling 36 points all three keypad modes at this
row and the display resolves glyphs by *cell position in the table*, so an ASCII buffer finds
its letter at the same cell and renders the same art - no mode re-pointing, no new art, and
old kana saves keep the ruling-36 "grid-aligned Latin" behaviour.

Mapping: A-Z/a-z/0-9 and `．，’”！？：；／＆＃＊＠＝＜＞（）` take their ASCII equivalents;
cells with no half-width glyph (full-width space `0x8140`, `♪ 0x81F4`, `☆ 0x8199`,
`0x8445` shown as © by the art, arrows `0x81A8/0x81A9`) become space `0x20` - the record
printer's bit2 picks one width mode per string, so a mixed-width buffer would render the
full-width cells blank. The grid art is untouched; the ~9px narrow rendering of an ASCII
buffer is the composer/record wiring (NameDisplay slice), not this stage.

## pass 143: commit-path map + freeze bisect (2026-12-13; the parked set stays parked)

Disasm map of what the halfwidth set has to survive, base ROM:

- Dispatch `0x1A988` (jump table `0x1A9A8`). State 4 handler `0x1AC08` = the commit:
  cell value via `0x1AD4C`, writer `0x1AD68` (buffer `r5+0x10`, slot `[r5+0xf]`,
  stride 2: hi `strb [r2]`, lo `strb r1,[r2,#1]`), then counter reset + state 5 at
  `0x1AC30`. The slot cap block `0x1AC80` (increment while <=3, wrap `[r5+0xd]`/`[r5+0xe]`
  to 0x0d/05 at ==4) runs in **state 5**, ~2 frames after the write, then state 2.
  Struct `r5 = 0x0200B144`: `+0xd` col, `+0xe` row, `+0xf` slot, `+0x10` 8-byte buffer.
- The state-4 handler's `bl 0x21648` reaches the composer `0x25494`, which clears
  `[r7+0x11]` cells as 8140 pairs and then draws through `0x60D5C` (SWAR zero search)
  + `0x60DA0` (byte copy until NUL): both are byte-wise NUL-terminated, so an
  8-byte fully-filled halfwidth buffer has no in-buffer terminator.

Bisect on scratch copies of the current build (route `work/gfx/p146/route_del2.txt`,
dumps at f6920 and f6380-6500):

| scratch | edits | result |
| --- | --- | --- |
| row table only | cells -> 0x00XX | pad loop clobbers every char pair with 8140 (hi 0x00 reads as empty); band blank; slot still advances |
| row + cap + validator | as left | same clobber; commit progresses |
| writer/pad/cap/val/literals only | no row table | **freeze** at the first commit |
| full parked set | all | **freeze** at the first commit |

Freeze = state word `0xB144` stuck at 4 and frame counter `0xB14C` stuck at 271
across f6380-f6500 (first-commit frame never completes), slot stuck 0 with one byte
written. It isolates to the writer-geometry edits, not the row-table values. The
writer's pad loop reuses `r3` as value pointer AND counter (bound read `[r0+0xd]`
with `r0` = row-table value pointer), so stride-1 edits change what the pad loop
walks; together with the NUL-terminated composer utils that is two interacting
unknowns - static modeling is exhausted, the next probe must trace at runtime.

Next leads, ordered: (1) poke/shot bisect inside the writer edit groups (one group
per run, dump slot + counter +20 frames per press) to name the hanging instruction;
(2) cap the composer copy length at 8 at `0x254F6-0x25500` (4 free bytes: needs a
code cave or caller-side guard) or pin what owns `0xB15C..` for a reserved NUL;
(3) stride-2-preserving encodings (BE16 `0x20XX` or unused `0x81XX`) after checking
band/printer tolerance for invalid SJIS leads; (4) pin the composer clear-count
field `[r7+0x11]` source (object template chain `0x2CEA60`) before geometry work.

Build-byte correction: `0x1AA9C` in the current build is `40810000` (= JP). The
"B-delete literal zeroed by a landed stage" claim applies to the parked draft's
`CODE_EDITS` row, not to a shipped stage; status bullet corrected in pass 143.

## Pass 144 (2026-12-13): freeze bisect - the writer edits livelock, spin = writer body + BIOS
Full record: `docs/passes/pass-144-2026-12-13-8char-freeze-bisect-spin-lives-in-writer-plus-bios.md`.
Eleven single-group poke scratch ROMs run through route_del2 (commit two chars), WRAM dump +
state struct at 0x0200B144 + 200-frame CPU-PC histogram per run (`tools/mgba_pcprobe.py`):

- FREEZE set, each edit alone: `0x01AD74` (nop the lo-byte store), `0x01AD7E` (nop the
  `rsbs`), `0x01AD80` (nop `adds r6,r0`). Innocent: cap `<=3`->`<=8`, filler literal,
  pad shift, every validator edit, `r6 = 0x20`, untouched.
- The spin is a livelock, not a hang: the cycle alternates the edited writer instruction with
  its successor plus BIOS `0x1A8`/`0x8` (writer re-runs ~every 2 frames, per-frame BIOS SWI
  still fires); healthy idle spins at BIOS `0x1F8`. State stays 4, tick frozen.
- Frozen WR_B struct: buffer slot 0 pair `(0x82, 0x40)` - hi store ran, lo store nopped, lead
  byte sits on stale pad lo. [INFERENCE] the scene re-enters the writer every frame because a
  downstream validity check rejects the emitted pair; handler tail `0x1ACBE` confirms
  `bl 0x1ADA4` (validator) + `cmp/bne`, but the branch that keeps state 4 is off-paper
  (handler head `0x01AC08-0x01AC6E` still undisassembled).
- Consequence for the patch: the writer body's three stores are load-bearing; the cap patch
  surface is the cap/validator pair plus the composer NUL-termination problem (lead 2 above),
  not writer geometry.
- Next probe: disassemble `0x01AC08-0x01AC6E` and trace the writer's return path to name the
  retry branch; then revisit lead 2 (composer copy cap at 8).

### NameDisplay slice (2026-12-13): the display side needs no change
The name band's live-render trigger is dead upstream of the display slice in EN (blank for every
content variant while JP renders live); the record row already renders ASCII narrow and clean, so
no display-code change is needed there. Open: D1 composer fill-stride hygiene proven on a scratch
copy but not landed; the 5-char cap itself still unpatched (GuardTrace probes stand; the pass-143
bisect above). The B-delete literal `0x1aa9c` is intact in the current build (`40810000` = JP):
the "zeroed by a landed stage" claim applies to the parked pass-141 draft, not to any shipped
stage (pass-143 build-byte check). Report: `work/gfx/p142/display_report.md` (untracked).

### NameCapBoot slice (2026-12-14): the cap is the seed glyph count; the normalizer is the real blocker
The creation cap `row+0x12` is r8 = the seed string's total glyph count (measure accumulators
summed at COPY8, width and space request from the same r8), so an 8-glyph ASCII seed measures
cap 8 naturally - no creator patch is needed or correct, and the forced-cap hook is unsafe for
ANY row (cap above the width allocation => printer overrun => BG stomp). The 4-glyph clip exists
only because the boot-load normalizer flattens the name to four `81 40` filler pairs before the
row is created at scene init f4570; its address is still unlocated (SJIS-immediate scans = zero
hits). Full disasm, hook iteration history, dead leads and open leads:
`docs/passes/pass-152-2026-12-14-8-char-name-cap-is-the-seed-glyph-count-forced-cap-hook-falsified-unsafe-normalizer-unlocated.md`.

### Cap-7 entry landed + the entry-time display wall (evidence, 2026-12-16, pass 169/166-167)
The user's "only 4-5 chars enter" report splits into two facts, measured apart:
- **Entry cap**: cap-7 hook LANDED (pass 169, decision 47, `patches/nameentry_cap7_hook.tsv`):
  live-input matrix on the built ROM - 4/6/7-char commits land at 10 px pitch inside the plate,
  confirm exits clean at every count, over-cap presses fall through to confirm exactly as the JP
  cap-4 base does (control run on the JP ROM). On-screen proof of 7 chars: `AAAAAAA` in the
  entry plate, `work/qa/p176/bed_sheet.png` (untracked scratch area), rows 1-3 of the sheet.
  The 4-5 char wall the user saw predates the hook (v0.7.11 and earlier ships the JP cap-4).
- **Display wall (CLOSED by the shipped stack, pass 178 falsified the widen slice)**: the wall as
  written ("the purple name band is 5 cells wide of plate art; a 6th/7th char renders past it as
  empty-bracket markers on grey") described the pre-cave live-8 stack at 16 px glyph pitch, not
  the shipped tree. Pass 178 re-measured on a scratch ROM built from the current tree
  (`work/gfx/nameband/scratch_before.gba`, route `tools/routes/name_entry_7char.txt`, shots
  `work/qa/p178/`): the plate spans x81-159 (80 px = 8 cells at the shipped 10 px glyph pitch),
  6 glyphs ink x82-141 at f5950 and 7 glyphs ink x82-151 at f6000 - fully inside the plate with
  an 8 px right margin - and the band row carries zero dark pixels right of the plate (x160-239)
  or left of it (x0-80): no empty-bracket markers at any count while typing. Vision-read of the
  6x crops `work/qa/p178/band_f005950_6x.png` / `band_f006000_6x.png`: 6 and 7 clean A glyphs on
  solid purple, no overlap, no kana-era ink. The widen-to-7-8-16px-cells plate redraw is
  falsified: at the shipped 10 px pitch a 112-128 px slab would hold 70 px of ink with 40-50 px
  of empty purple, overwrite the grey scene chrome at x160-208 (168 fit-GO: no band art lives
  there), and the face run is code-authored at scene init (DMA blit loop, pass 168i), so widening
  is authoring-loop/DMA code surgery whose lever history is falsified (168 f-k, g, h/i, k, l, m,
  n, o, p, r). No stage shipped; see `docs/passes/pass-178-*.md`.
  In-match panel and record-row name clipping stay document-not-fix per pass 165 / Known limits.
- **Pass 185 reopened and closed the wall (2026-12-16)**: pass 178's scratch predates the
  pass-179/180 fold chain (c30ff16); on the current tree the wall was real again, root cause = the
  pass-180 freeplay skip sink assembled right after the gate push made the five range compares and
  the pitch-10 cave dead code (16 px engine layout = 5-cell plate, chars 6-7 on grey). Fix =
  reorder the sink after the pin body in `tools/build_beg_oam_hook.py` (TSV regenerated; plate art
  and cap7 hook untouched). Proof: scratch `work/gfx/p185/` shots7b 10 px ladder inside plate
  81-159 at 4/6/7 chars + vision (no grey brackets), beg_page/freeplay sanity clean,
  reachability pytest mutation-checked against the dead bytes. See
  `docs/passes/pass-185-*.md`.
