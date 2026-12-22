## Pass 243 (2026-12-22): Sai-intro clip reworded, story classroom vision-gated, cyan name answered

Build 61e72921; check.py 687 passed; vision gate clean (104 rows re-shot,
104/104 judge_batch; 84 recorded, 20 garble flags on byte-identical shots
kept their prior pass verdicts - small-font/mid-draw judge noise, human-read
clean on match_tabs@15400 / komi_values@18060).

### Clipped Sai self-introduction (user report: "I was left", ending missing)

The three EN lines at script.tsv 0x271217 / 0x271252 / 0x2712a1 carried two
`↓` breaks (three rows) where JP wrapped in two. Reworded to one break,
both segments <= 28 chars (dlgwrap capacity), <= 56 chars total:

- 0x271217: "I am Fujiwara no Sai, ↓a teacher of go in Heian."
- 0x271252: "Incident: I was expelled, ↓leaving my go unmastered."
- 0x2712a1: "Wandering soul that I am, ↓I met Hikaru and returned."

Gate: `test_sai_intro_block_fits_two_rows` (tests/test_scriptmap.py) pins
the whole 0x2711bd-0x27133e block to <= 1 break and <= 56 chars.
**Proof limit (honest):** the Sai-intro scene itself is not reachable by
any key route - the town map's cursor is invisible at shot resolution and
dpad/A only enters Home; the scene appears to be map-gated behind the
School. The reword fits under either failure theory (2-row box or
typewriter timing), but no cold-route vision shot of the scene exists.
Do not claim the scene is vision-proved.

### Story dialog automation

- `tools/qa_tour.py`: new `story_classroom` screen - tools/routes/story_diag2.txt
  at 14 settle frames f11460..f19780 (every second A-press through the
  classroom intro). All 14 judged clean (kana/garble/token no, style yes).
- `route:story_dialogs@20799` terminal-frame row shot and judged clean.

### Player name in cyan - answered, fix still open

Vision-proved (work/qa/diag2_conf f013700): the inserted player name
renders cyan while surrounding body text is white. Cause: the dialog
engine colors text by the last speaker-name marker (Ⅲ...Ⅰ); the
player-name token Ⅲ①Ⅰ expands through the same marker path and inherits
the cyan speaker color instead of the default white body color. The
glyph blitter is at 0x08005084 (called indirectly through a jump table -
no BL or pointer references), so the color assignment lives upstream in
the text decoder, which is not yet located. **More chars? No.** The
8-char cap is enforced at name entry (pass 190 namewidth hook) and by the
fixed name buffer; color is only a palette attribute on the tilemap
entry - unifying it cannot raise the cap.

### Open

- Cyan name color fix: locate the dialog text decoder (jump-table
  dispatch from 0x08005084's caller chain) and force the default palette
  when expanding the ① token.
- Sai-intro scene route: crack the town-map cursor (dpad moves 1 tile;
  A enters only on the exact location tile) to reach the School.
