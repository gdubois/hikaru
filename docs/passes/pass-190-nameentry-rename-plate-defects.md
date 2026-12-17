## Pass 190 - nameentry/rename plate defects

Owner: PlateFix. 2026-12-17. D1-D8 root-cause, fixes landed, verdicts.
Builds on the pass-189 repro
(`docs/passes/repro-189-nameentry-rename-plates.md`). Builds on the repro follow-up
diagnosis doc of the same pass number (root-cause measurements quoted below).

Fix landed as `patches/nameentry_ascii_hook.tsv` (GFX_STAGES, `build.py` line 34); the
pass-184 `namewidth_hook` cave is dropped from GFX_STAGES (superseded). Proof ROM:
`work/gfx/p190/scratch.gba` (cold WSL runs; every shot below read with vision).
Regression tests: `tests/test_nameentry_plate_rootcause.py` (WSL-green).

## The storage/reader family: D1, D2, D6, D7 - FIXED

Root cause (two coordinated bugs, one fix):

1. **Wrong encoding.** The namewidth cave at `0x08070938` gated on lead `0x82` and
   stored the SJIS *trail* byte. The row table cells are standard JIS X 0208
   full-width codes (`Ａ` = `0x8260`), so every converted char was the wrong glyph
   (`A`->`0x60`, `8`->`0x57`, `!`->raw `81 49`, RN `B`->`0x61`) = **D6**.
2. **Stride mismatch.** The band composer `0x08025494` copies the name stride-1
   NUL-terminated (SWAR zero-search `0x060D5C` + copy `0x060DA0`), while the hook
   wrote stride-2 `[byte, 0x00]` per char: the first `0x00` truncated the band to one
   wrong glyph = **D1** (letters never render), **D2** (saved name `61 00` at SRAM
   `0x2A0` invisible on RENAME arrival), **D7** (caret vanishes leaving a bar/tick).

Fix (landed): `nameentry_ascii_hook.tsv` converts the alnum row table to stride-1
half-width ASCII cells `(ascii, 0x00)` and applies the stride-1 writer/pad edit set
(`0x0801ACE4`, `0x0801ACF0`, `0x0801ACF2`, `0x0801ACF4`, ...); the buffer is now
`ASCII ASCII ... 00` in `0x0200B154..`, exactly what the composer reads.

Vision proof (scratch ROM, cold):

- `work/gfx/p190/d45/scratch_gba_f006000.png` - after 6 commits the band shows
  `AAAAAA` + caret box: typed letters render (D1), codes are `A` = `0x41` (D6, RAM
  dumps `work/gfx/p190/d45_*.bin` via `work/gfx/p190/analyze_kp.py`: `41 41 41 41 41 41`),
  caret present after commits (D7).
- `work/gfx/p190/rn_arrival/scratch_gba_f005435.png` / `..._f005560.png` - RENAME
  arrival band shows the saved name `a` + caret (D2 fixed; route
  `tools/routes/repro_rename.txt` with the p189 user save).
- `work/gfx/p190/ne_steps/`, `work/gfx/p190/rn_steps/` - per-step cold drive shots.

## D4 - cursor auto-jumps to OK: engine quirk, JP parity proven (documented)

The cap block forces the cursor to (col 13, row 5) = OK when `slot == cap`
(base cap 4; cap-7 hook moved the trigger to 7). JP parity probe
(`work/gfx/p190/probe_d45b.txt`, dumps `jpd45_*.bin`, shot
`work/gfx/p190/jpd5/Hikaru_no_Go__Japan__gba_f005600.png` = bedroom): on the SAME
route the **unmodified JP ROM** auto-parks at OK with only slot 4 and the next press
commits OK and exits the plate (state 8). Build shows the same park
(`work/gfx/p190/d45/scratch_gba_f006000.png`, cursor on OK). Engine behavior, not
translation-introduced. **Ledger proposal:** record D4 as engine quirk (name-full
parks cursor on OK); optional future gate: fire the park on the commit path only.

## D5 - hiragana/katakana modes: engine inputs proven; build draw regression OPEN

Measurements:

- The mode byte `0xB150` is NOT stuck at 0: **SELECT cycles it 0->1->2->0**
  (handler `0x0801AAA0-0x0801AABC`: `ldrb +1`, wrap `>2`->0). Probe
  `work/gfx/p190/probe_d5.txt`, dumps `d5_5120/5190/5260.bin` = mode 1/2/0. The
  repro never pressed SELECT, hence "mode byte 0 in every dump".
- Cell-index mode set also exists: `0x0801ABE4-0x0801AC04` sets mode 0/1/2 from row
  index 82/84/other - the old (5,7)/(5,9) "mode-code cells". The ascii row table
  repurposed those two slots as `7`/`9`: cell-press mode entry is gone **by
  translation design**. **Ledger proposal:** policy decision - keep Latin-only
  cell presses (modes via SELECT) or restore mode codes in two row slots.
- **Build-only regression (open bug):** at mode 1/2 the build draws the mode-0 ascii
  rows while JP swaps to the kana grid at the identical frame
  (`work/gfx/p190/jpd5/Hikaru_no_Go__Japan__gba_f005120.png` kana grid vs
  `work/gfx/p190/d5/scratch_gba_f005120.png` ascii rows; mode byte = 1 in both
  dumps). Tables are intact in the build (`0x080682C4` kata, `0x080681F0` half-kata
  byte-identical to JP; test pins this), so the fault is the mode->table selection
  path in the draw/commit handler (array `0x08145190`: `[0]=0x080682C4,
  [1]=0x080681F0, [2]=0x0806811C`; the ascii hook overwrote `[2]`), not table
  damage. Root-cause hunt stopped at the budget line; shots + dumps above are the
  repro. **Ledger proposal:** open bug "RENAME/NE plate ignores mode byte for row
  selection in translated build (JP parity: kana grid at mode 1)".

## D3 - header marquee clips: documented with measurement

The clipped header ("ENTER A NAME AND PRESS THE OK") is not ASCII in any repo table
(byte search dead, recorded by the diagnosis doc); it is a v0.3 in-ROM UI-bank row.
Measured string width ~247 px > 240 px screen: with a scrolling window the head or
tail must clip in most phases (shots `rn_arrival/..._f005560.png` mid-scroll shows
the cut entering from the right edge). Fix boundary: locate the UI-bank row offset
in the built ROM, then shorten the retranslation via a stage row or re-phase the
marquee window. Not landed (offset hunt + vision loop needs its own pass).

## D8 - auto-repeat asymmetry: engine quirk, root-caused (documented)

Repro measurement: three 4-frame left holds at the row4/row5 boundary moved 7 cols
(col10->col3, w6102) while right holds moved 1 col each. Disasm root cause: the
RIGHT step is `+1` col normally but `+2` in the row>4 && col>6 region
(`0x0801AAD2-0x0801AAE2`: `cmp #6 / bls` +1-path else `cmp #0xc / bhi` + `adds r0,#2
/ strb [r5,#0xd]`); LEFT is uniform `-1` (`0x0801AB00-0x0801AB0A`). Region-dependent
stride in the engine move handler = the asymmetry; not translation-introduced.
**Ledger proposal:** engine quirk (row-boundary auto-repeat stride asymmetry).

## Verdict table

| defect | verdict | proof |
| --- | --- | --- |
| D1 letters never render | FIXED (ascii hook stride-1) | d45 f6000 band `AAAAAA`; test_committed_codes |
| D2 saved name invisible | FIXED (same) | rn_arrival f5435/f5560 |
| D3 marquee clips | documented (247px > 240px, UI-bank row) | rn_arrival shots; diagnosis doc widths |
| D4 auto-jump to OK | engine quirk (JP parity) | jpd5 f5600 bedroom vs build d45 f6000 |
| D5 modes unreachable | SELECT cycles mode (engine); cell modes by design; build draw regression OPEN | d5 dumps+shots vs jpd5 shot |
| D6 garbled codes | FIXED (ascii row table) | d45 dumps `41...`; test_row_table |
| D7 caret artifacts | FIXED (same family) | d45 f6000 caret present |
| D8 repeat asymmetry | engine quirk (`0x0801AAD2` +2 region) | repro w6102 measurement + disasm |

Tests: `tests/test_nameentry_plate_rootcause.py` - row-table ASCII pin, cave-drop
pin, stride-1 writer pin, composer stride-1 pin, kana-table intact pin, and a
WSL-only emulator drive (cold boot, 3x 'A' commits, buffer == `41 41 41`).
Route: `tools/routes/repro_pass190_fix.txt`.