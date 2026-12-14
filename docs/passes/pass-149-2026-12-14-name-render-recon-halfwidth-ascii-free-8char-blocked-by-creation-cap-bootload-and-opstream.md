# Pass 149 (2026-12-14) - Name render recon: half-width ASCII is free, but 8-char hits the creation-time cap and boot-load name normalization

No build, no battery, no release. Recon-only pass - the render side of the 8-char name
question, complementary to pass 148 (input/op-stream side; that decode is still open).
Base JP ROM `rom/Hikaru no Go (Japan).gba`; scratch ROMs, shots and dumps under
`work/gfx/p149/` (route `r_band8.txt`, pad reached f6380; name band box y4..22, x81..159;
scratch save `save0.sav` = zeroed 32 KiB SRAM). Probe: `measure_band.py` (column-profile ink
runs). Full trace with every address: `work/gfx/p149/RECON.md`.

Context: the user's name tasks were (1) speaker name back to cyan and (2) player name in
white + "narrow" rendering. Pass 147 landed the speaker revert and verified the player name
white+narrow on match/record/kifu. This pass is the deeper render recon behind the follow-up
"8 chars" ask: can a name render half-width, and what would it take for 8 of them?

## (a) Name render path
- Keypad object EWRAM `0x0200B144`; typed buffer 8 bytes at `0x0200B154` (4 pairs; the
  pass-148 NUL pin is `0x0200B15C-0x0200B15F`). The handler writes a pair then
  `bl 0x08021648` (composer push). Composer `0x08025494` (SWAR zero-search `0x060D5C`,
  byte-copy-until-NUL `0x060DA0`) copies the buffer into scratch `0x0200DFF8`, sets the row's
  string pointer, then `bl 0x08028B70` (setter).
- Setter `0x08028B70`: `str r1,[r0,#8]` (string ptr), reads byte `[r0+0x1A]`, ORs
  `(arg&1)<<2`, writes it back - **byte +0x1A bit2 is re-settable per commit from the setter
  argument's bit0**.
- Name-band row object (EWRAM `0x010894` this run): `+0x08` string ptr, `+0x12` u16 glyph
  cap, `+0x16` u16, `+0x1A` byte flags. Created once at scene init (f4570) by the shared row
  creator `0x08028424` (cap store `0x0802850A` `strh r0,[r4,#0x12]`; flags built at
  `0x08028478-0x08028498`).
- Printer `0x08028590` walks the string from `+0x08`, bound = cap `+0x12` (`ldrh`+`cmp` at
  `0x080285E6` / `0x080286BE` / `0x08028730`), classifies each lead byte and picks the glyph
  table at `0x08028BC0` / `0x08028BFA`: SJIS lead (>=0x81) -> full-width stride-64 art
  `0x08068F7C` (16 px cell, two vertical tiles); ASCII lead (<0x80) -> half-width stride-32
  `0x0806CF7C` (8 px). The record printer's stride-32 vs stride-128 pair (`0x0806CF7C` vs
  `0x0808A584`) is the same selection one level up.

## (b) Width selection: no scale flag, two selectors
There is no per-row scale flag in the glyph tables and no ROM-wide scale byte (confirms
pass-100). Width is chosen in two places:
1. **Per-glyph, by lead byte**: the printer's table select maps SJIS lead -> 16 px
   full-width, ASCII lead (<0x80) -> 8 px half-width. An ASCII name therefore already
   renders narrow with no edit at all (probe B: ASCII bytes in the buffer rendered at 8 px
   pitch on the base ROM). The "player name renders full-width" observation is the kana name:
   full-width is the glyph class of SJIS lead bytes, not a name-specific setting. This is the
   render-level mechanism behind the narrow ASCII name pass 147 verified.
2. **Per-row, by bit2 of `+0x1A`**: when bit2 is set, even SJIS (kana) glyphs are taken from
   the half-width stride-32 table at 8 px pitch. Set at row creation (creator argument bit0
   ORed into bit2) and re-settable per commit (setter argument bit0). Empirical proof: poking
   `0x14` into `0x020108AE` (row `0x010894` +0x1A, bit2) on the base ROM re-blitted the band
   with the two kana glyphs at 8 px pitch from the half-width table (shotsB/j; column profile
   pitch 8 at x90/98/106/115 vs 16 px pitch before). The earlier "dirty bit" reading of bit2
   is wrong/incomplete: bit2 flips width and likely doubles as the re-render trigger.

## (c) The band cap is a creation-time glyph count, never updated
`+0x12` (u16) is a glyph COUNT, not a width. It equals the number of characters in the
string present at row creation, measured by `0x08028A64` (per-char lead-class measurement,
three accumulators summed at `0x080284B6` into r8, stored at `0x0802850A`). It is never
updated afterwards: the setter touches only string ptr + flags, commits don't touch it, and
the row is not recreated on commit (probe B: cap still 4 after an 8-byte string commit). Cap
4 with an 8-glyph string clips at 4 glyphs regardless of width.

## (d) Boot-load normalizes non-SJIS name bytes to pads
Boot save-load reads SRAM `0x0E0002A0` (name field, NUL-terminated, strcpy-class copy
`0x060D10`, no internal cap). With a valid save body (other fields survive to f100) but an
8-byte ASCII name at `0x2A0`, SRAM `0x2A0` reads `81 40`x4 + NUL at f100 - non-SJIS pairs
are replaced by full-width-space filler before the scene ever seeds. Scene init f4568 also
flushes the pad blob back over SRAM `0x2A0` (byte-copy pc `0x028DE0`, lr `0x028EFD`, source
IWRAM blob). The normalize itself runs inside boot-load on a path that does not trip SRAM
write watchpoints (first watched hit on `0x0E0002A0` is the f4568 flush, old byte already
`0x81`) - **address not located; boot-load window f0-f100, watchpoint-invisible**.

## (e) Field geometry: 8 half-width fit, 8 full-width do not
Band inner field: box x81..159; glyph cells start at x90. Measured half-width pitch = 8 px
(ASCII-only probes agree). 8 half-width glyphs = 8x8 = 64 px -> x90..x154, inside the box
(right inner edge ~x157): **YES, 8 half-width glyphs fit**, ~3 px margin. The current
4-kana full-width name spans the same 64 px (x91..x155 at 16 px pitch), and 8 full-width
glyphs (128 px) would not fit. The ~139 px figure from passes 98/100 is the kifu-summary
name row, a wider field than this band; the band itself is the tight one at ~67-69 px of
usable ink width, and 64 px fits it.

## Verdict
The display side is FREE: half-width ASCII renders automatically (no scale flag, no edit),
and kana can be forced narrow via row `+0x1A` bit2. But full 8-char is gated by three things:
1. **Op-stream/input** (pass 148): the scene op stream skips the keypad dispatch once the
   buffer holds non-SJIS bytes and slot >= 1/5, so presses >= 6 and poked entry die. The
   decode is still open.
2. **Creation-time cap** `+0x12`: baked into the shared row creator `0x08028424` (measured
   from the seed string at creation, never updated); an 8-char name exceeds the 4-char kana
   cap. Persistent-edit candidates: force bit2/cap in the creator at `0x0802847C-0x0802847F`
   (shared-template caveat - every row object goes through it, so a dialog-row sanity check
   is required first), or a per-row caller bit (no free halfword in creator/setter/composer,
   so no minimal conditional patch exists).
3. **Boot-load name normalization**: an 8-byte ASCII save name is normalized to `8140` pads
   before it reaches creation; the normalizer address is not located.
Per Main's stop-clause: reported, not forced. Rendering is feasible; the three blockers
(input op-stream + creation cap + boot-load normalize) must be solved together.

## Open items (recon scope)
- Exact boot-load normalizer address (effect proven; watchpoint-invisible path).
- Whether dialog/body rows share creator `0x08028424` (decides safety of a forced-bit2 patch).
- Cursor bracket position after re-blit landed at x160 (box edge) rather than after the last
  glyph - cosmetic, not investigated.

## Artifacts
`work/gfx/p149/RECON.md` (full trace), `measure_band.py`, shots `shotsA/` and `shotsB/`, RAM
dumps `rowJ.bin`, `wD5600.bin`, `sram100.bin`, `sram100b.bin`, `ew4400.bin`,
`iwram4400.bin`. All gitignored scratch.