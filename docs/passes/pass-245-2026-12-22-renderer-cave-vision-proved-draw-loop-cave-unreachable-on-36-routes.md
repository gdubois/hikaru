## Pass 245 (2026-12-22): renderer cave vision-proved; draw-loop cave unreachable on 36 routes

Build 0078b2eb unchanged (no ROM edit); check.py 691 passed; vision gate
clean, 108 rows. Closes the second name-colour surface from pass 244.

### The question

Pass 244 fixed the player-name token (1 in script.tsv) in the
dialog expander (cave 0x0809FF6C, [sp,#0x38] mode zeroing) and proved it
on `name_colour@9190`. Two other 0x87-dispatch sites draw the same token:
the renderer (0x08027xxx, hook 0x08027764) and the draw loop
(0x08027B24, hook 0x08027FD6), both given caves in
`patches/name_colour_cave.tsv` but unproven - they fire only when the
0x87 second byte is 0x40 (name marker) and the dispatch reaches them.

### Method: instrumented scratch ROM

`tools/name_colour_probe.py` builds `work/qa/name_caves/instr.gba`:
trampoline stubs at 0x0809FFD4/0x0809FFF4/0x080A0014 record cave id 1/2/3
in WRAM 0x0203FFFC, then branch to the real cave; hook sites re-pointed
at the stubs with a `bl`. Scan reads the flag at run_frame speed
(~2.4 s per 9190 frames); `shot` captures the first frame a cave fires.
Verified on the EN build: stubs disassemble correctly, hook sites bl to
them, and the scan reproduces the pass-244 expander hit (name_colour
id 1 @ f8622).

### Results

- Renderer cave (id 2) fires on 3 routes: `repro_dialog` f17891,
  `match_values` f28033, `kifu_saved` f13922 - all the in-match side
  panel repainting the name plates. Vision-read on the instrumented
  ROM, then re-shot on the real build via `vision_tests --shoot` and
  vision-read again: player name pale white, identical to Akari's
  plate, not cyan. Gated permanently as SCREENS rows
  `name_panel_dialog@17891`, `name_panel_values@28033`,
  `name_panel_kifu@13922` (the superseded `route:match_values@33059`
  row was pruned).
- Expander cave (id 1) fires on story routes only (repro_dialog f17891
  is the first; story_school, story_dialogs likewise).
- Draw-loop cave (id 3) fires on **none** of the 36 vision-gate routes.
  Statically it can only fire via 0x08027B24, called only from
  0x08017BD2 (in 0x08017B60, called only from 0x08019098), and
  0x08019074 - the VBlank handler (interrupt-vector entry at file
  0x100, no BL callers) - runs the draw loop every frame. The cave site
  0x08027FD6 is reached only when its text buffer carries a 0x87 marker
  reaching that dispatch branch; no routed surface supplies one. The
  draw-loop cave is therefore inert in practice: shipped, structurally
  tested, and unreachable on every surface the tour covers. Do not
  treat its absence of hits as a stub failure - the stub was verified
  byte-level before the scan.

### Answer to the original question (pass 244 follow-up)

Rendering the player name like the rest of the text was achievable
without widening the entry field: the token's cyan was a render-mode
inheritance (mode 1 = speaker colour), zeroed in the expander and
renderer caves. The 8-char entry cap is entry-side (pass 190 D5) and
untouched by this fix.
