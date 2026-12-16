## Pass 184 (2026-12-16): name-width hook cave runs but the live pair word defeats the lead gate

Open-bugs U2 fix slice. The dialog/band speaker name renders full-width wide-pitch
while body text is half-width narrow (build/name_render.ss0). This pass pins the
writer, ships the hook machinery, and records the residual that keeps the live
proof open. Nothing is committed: the acceptance proof (on-screen narrow cyan
name) is not met, so the commit point was never requested.

### Mechanism pins (measured)
- Writer: the name-entry grid handler stores each typed char into the keypad copy
  0x0200B154 as a custom full-width pair - lead byte 0x82 plus trail byte = the
  ASCII code ('B' -> 82 42), NOT real SJIS (0x8260.. block). Site 0x0801AD72:
  `strb r0,[r2]` (lead; r0 = r1>>8 computed at 0x0801AD70) + `strb r1,[r2,#1]`
  (trail) + `movs r1,#0`, bytes `10 70 51 70 00 21`. Watchpoint f4841 on the r4
  route fires inside it (work/gfx/p184 dumps).
- Every downstream reader inherits the pairs: band push copy 0x0200DFF8, dialog
  line staging, record header. The dialog printer classifies any lead >= 0x81 as
  a full-width glyph at 2-cell pitch (pass-149 tables 0x08028BC0/0x08028BFA), so
  the name lands wide while half-width ASCII body text lands narrow.
- Free run for the cave: 0x08070937..0x08070A3A (263 zero bytes on base, unused
  by every GFX stage - grep of patches/*.tsv offsets clean).

### Hook (shipped in tree, uncommitted)
tools/build_name_width_hook.py emits patches/namewidth_hook.tsv (stage appended
last in build.py GFX_STAGES): site word -> `bl 0x08070938` + nop over the moved
`movs r1,#0`; cave at 0x08070938 masks the pair word's lead byte (lsls #8 /
lsrs #24), compares 0x82, gates trail 0x20..0x7E, hit stores trail + zero byte
(stride-2 slot stays NUL-clean), miss replays the site's original two stores.
Stride-2 indexing, cap counter and NUL logic untouched. tests/test_name_width_hook.py
regenerates the tsv and pins the site word + cave decode (3 passed).

### Live evidence (scratch work/gfx/p184/scratch.gba, route work/gfx/p176diag/r4.txt)
- Cave executes and is byte-safe: with the hook in, B154/DFF8 at f6200 read
  `82 60 81 40 x7` / `81 40 x8` - identical to the pre-hook encoding, i.e. the
  miss path reproduces the original stores exactly, no corruption.
- But the conversion never fires: the lead gate misses the live pair word.
  Watchpoint pins for the next slice (change-type on 0x0200B154:4, f<5600):
  HIT f=4841 pc=07095A lr=01AD77 addr=0200B154 old=00000081 new=FFFFFF82
  access=1 - a write whose reported value is a dword-shaped 0xFFFFFF82 with the
  pc attributed two bytes past the miss-path strb, then further strb writes
  settle bytes 1-3 to 60 81 40. The simple "r1 = 0x??8260 pair word at the
  site" model is therefore incomplete: whatever register/width combination the
  handler actually passes defeats a byte-mask compare on r1. Next slice must
  dump r0/r1/r2 at the cave entry (ramwp --poke the cave to log, or arm the
  watch on the site with register print) before re-gating.
- On-screen proof blocked twice over: the classroom dialog route
  (tools/routes/classroom_speaker.txt) terminates in the bedroom for every input
  (pass-177 pin), and the name band at f4900/f5400 (work/gfx/p184/post2/band_*.png)
  shows the entry plate before any pair is settled - no route in the repo reaches
  a dialog line that prints the player name at sentence start.

### State
Hook files in tree, uncommitted (build.py stage line, tools/build_name_width_hook.py,
patches/namewidth_hook.tsv, tests/test_name_width_hook.py). U2 stays OPEN in the
ledger with the pins above. Blocker ping sent to Main: commit withheld pending a
route/scene that reproduces the wide name on-screen.
