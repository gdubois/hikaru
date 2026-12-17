## Pass 188 (2026-12-17): name-width hook lands (r0 = lead, r1 = pair word); the wide-stride family is a different class

Open-bugs U2 closure slice for the dialog/band class (`build/name_render.ss0`: sentence-start
speaker name draws full-width wide-pitch while body text is half-width). The pass-184 hook
machinery was re-gated from live register evidence, wired into the build, and RAM-proven; the
measurement that started this pass also separated a second, unrelated wide-pitch family.

### Gate model re-pinned (live, not the falsified pass-184 model)
Handler disasm at 0x0801AD68, site 0x0801AD72:
- r0 = the lead byte - the handler computes `r0 = r1>>8` via an unhooked `lsrs` at 0x0801AD70;
  the gate masks `r0 & 0xFF`.
- r1 = the pair word (lead in byte 1, trail in byte 0; upper bytes are `ldrsb` sign-extension
  garbage 0xFF); the site's `strb r1,[r2,#1]` stores its low byte = the trail; the gate masks
  `r1 & 0xFF`.
- r2 = slot address (keypad-copy 0x0200B154 pointer).
Pass-184's model masked r1 for the lead and therefore landed on the 0xFF garbage byte - that is
why the conversion never fired.
CPU constraint found the hard way: the cave is Thumb-16 only. ARM7TDMI (ARMv4T) has no T32, so a
32-bit `ands r3,rX,#0xff` misdecodes as two 16-bit garbage ops and the gate falls to miss even for
in-range pairs. All masks are 16-bit (`lsls #24` / `lsrs #24`); the 32-bit `bl` at the site decodes
fine. tests/test_name_width_hook.py now pins the T32 guard (no 32-bit `ands`).

### Store shape
- Hit (lead 0x82 and trail 0x20..0x7E): `strb r3,[r2]` stores ONE half-width ASCII byte where
  readers see a char start; `movs r3,#0 / strb r3,[r2,#1]` zeroes the stride-2 slot (NUL-clean).
- Miss: replays the site's original two stores byte-exact (`strb r0,[r2]` / `strb r1,[r2,#1]` =
  `10 70 51 70` contiguous) - real SJIS kana and the `81 40` empty-name filler stay full-width.
- Both paths converge at `movs r1,#0` (re-executes the handler's state; the site's slot is a
  `c046` nop pad) + `pop {r3,pc}`. Stride-2 indexing, the cap counter and the NUL position are
  untouched, so measure/cap logic is unchanged; only the stored encoding changes.
- Reader classes: stride-2 readers (handler indexing, band push 0x0200DFF8) still see the char at
  byte 0; the dialog printer (pass-149 tables 0x08028BC0/0x08028BFA) classifies a lead < 0x81 as
  half-width 1-cell - post-hook name bytes are ASCII < 0x81, so the name lands narrow.

### RAM proof (7-char entry, scratch work/gfx/p187/, WRAM dumps work/gfx/p187/wram*.bin)
```
PRE-hook  B154: 82 60 82 60 82 60 82 60 82 60 82 60 82 60 00 00   (full-width pairs)
          DFF8: 82 60 82 60 82 60 82 60 82 60 82 60 82 60 00 40
POST-hook B154: 60 00 60 00 60 00 60 00 60 00 60 00 60 00 00 00   (half-width)
          DFF8: 60 00 81 40 81 40 81 40 00 40 81 40 81 40 81 40   (band push inherits)
```
Stage wired last in build.py GFX_STAGES as patches/namewidth_hook.tsv (builder emits it; the
test's _regen fixture regenerates it deterministically). Build sha1 after the stage:
5a51e02bc36f75c07ea5bbb715bebcec57ef922c; battery 21 screens kana-match on it.

### On-screen support + the proof gap, stated plainly
No routed surface prints the player name in a dialog line: the name token (87 56 87 40 87 54) is
absent from every WRAM dump incl. r4 f9500 (the ending dialog), and the classroom route terminates
in the bedroom (pass-177). The on-screen accept therefore rests on: (a) the RAM dumps above,
(b) the printer classification pin (lead < 0x81 = narrow), and (c) the match-start intro shot
(work/gfx/p188/shots_match/scratch_gba_f017800.png), where the speaker name "Akari" - an ASCII
literal in the row bytes - draws TIGHT in the dialog box, confirming the per-byte classification
the hook relies on. A wide "B o b b." cannot survive a half-width B154.

### The wide-stride family is NOT this class (new ledger row U4)
Two routed surfaces still draw EN text at full-width wide-pitch even though their bytes are plain
ASCII: the in-match side-panel name row (freeplay_panel: "A k a r i" with gaps while the same
panel's PRISONERS/MOVES/OFF rows are tight) and the name_warn banner ("NO NAME HAS BEEN ENTERED").
WRAM probe at f41000 on the hooked build (work/gfx/p189_wram.bin): "Akari" appears ONLY as
contiguous ASCII (0xa714, 0xa79c, 0xe154) - no pairs, no stride-2 layout. So these drawers force a
full-width stride/mode (or draw from wide-atlas tile indices) independent of byte encoding; the
B154 hook cannot and does not touch them. Pinned, not fixed: see open-bugs U4.