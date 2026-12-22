## Pass 244 (2026-12-22): Story School dialog vision-gated; vision manifest 104/104 clean on the current build
Slice: coordinator. User rules: Story dialog routes get automated LLM-vision
checks; every route vision-checked; Sai's clipped "I was left" ending fixed;
player name must render like other text (not cyan).

### What landed
- `tools/routes/story_school.txt`: School entry via town map (right, up, A),
  600-frame settles, 13 A presses f9190..f16630. Requires the seeded save
  `work/qa/tsg/w9p.sav` (a cold boot lands on RECORDS). Stops at the
  interactive tutorial node (stone placement, not A).
- `tools/qa_tour.py`: `story_school` screen (13 explicit frames) + `SAVS`
  map. `story_classroom` (story_diag2) removed: its prefix ends at the desk
  room and never enters the classroom; the manifest's 14 rows for it were
  pruned. Frames are literal ints - `vision_manifest.screens()` reads
  SCREENS by AST and rejects comprehensions.
- `tools/session.py`: `Session(sav=...)` loads an SRAM image before the run
  (read-only; never writes back, seed stays pristine).
- `tools/qa_shots.py` / `tools/vision_tests.py`: `--sav` support, seed copied
  per job (mgba_run writes the save back; parallel JP/EN jobs must not share
  it). `shoot_group` takes `sav=` from `qa_tour.SAVS`.
- Expelled clip (pass 243 reword) vision-proved on the EN build:
  "Incident: I was expelled, leaving my go unmastered." full line, f011670.
- `tools/qa_kana.tsv`: `story_school_en.png` pinned at 0 kana hits.
- Vision manifest (`docs/vision/manifest.tsv`): full `--shoot` on build
  3af8dd74 - only 14 rows re-opened (13 story_school + route:story_diag2@21059,
  whose terminal is the RECORDS screen, clean English). All 14 judged pass by
  LLM vision; gate clean, 104/104 rows on the current build. The old
  `work/qa/vision/manifest.tsv` got a story_school row appended (its `record`
  would wipe 26 verdicts, so rows are appended, not re-recorded).

### Verification
- `python3 tools/vision_tests.py --check` -> clean.
- `python3 tools/qa_shots.py story_school` -> DIFF 6224 px, kana counts match.
- `python3 tools/check.py` -> 688 passed, 1 failed: `test_cave_map.py` -
  PRE-EXISTING, from the uncommitted pass-243 `name_colour_cave` work
  (`docs/re/caves.tsv`, `tools/stages.py`, `tests/test_stages.py` modified in
  the tree before this pass; `name_colour_cave_hook` writes 0x27FE8..0x27FEC
  outside every registered region). Not touched here. Fixed in the
  follow-up: registry rows corrected to the real sites (0x26E32 / 0x27764 /
  0x27FD6 gates; 0x9FF6C / 0x9FF80 / 0x9FFB0 caves), and the expander cave
  zeroed `[sp,#0x3c]` (caller slot 0x38) instead of the mode slot - now
  `[sp,#0x38]` (caller 0x34); `name_colour@9190` vision-gated pass on build
  0078b2eb, check.py 691 passed.
- Build deterministic: two `build.py` runs -> sha1 3af8dd74 both times.

### Tree state
Uncommitted: `tools/session.py`, `tools/qa_tour.py`, `tools/qa_shots.py`,
`tools/vision_tests.py`, `tools/qa_kana.tsv`, `tools/routes/story_school.txt`,
`docs/vision/manifest.tsv`, `docs/vision/verdicts.json`,
`work/qa/vision/manifest.tsv`, plus the pre-existing pass-243 cave diffs.
Not committed or pushed (user did not ask this pass).
