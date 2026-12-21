## Pass 239 (2026-12-21): caret cave Thumb-2 `ldr.w` removed - intro looped forever; pure Thumb-1 via r3

Slice: pass-238 uncommitted work (caret cave relocated 0x9FF00 -> 0x9FF48 to make room
for the dlg_width_cave at 0x9FF20, desc[4] gate added) broke the boot: the intro
cycled the KONAMI logo forever and never reached the title. Root cause found by
bisecting hook sites on scratch ROMs, then a cave-entry probe (pc prefetch +2):
`ldr.w r2, [r10, #4]` is a 32-bit Thumb-2 encoding; the ARM7TDMI has no Thumb-2
and decodes the pair as a BL, jumping wrong. Nopping the `ldr.w` un-stalled the
intro; forcing the gate always-pass did not. The builder comment claiming
"ARMv4T executes Thumb-2" was false.

Fix: `mov r3, r10; ldr r2, [r3, #4]` (r3 is dead across the 0x08005814 site,
first written at 0x08005840). Cave stays 36 bytes, all 16-bit. Builder asserts
every instruction is size 2; `test_caret_gate_conjunctive.py` interpreter gained
`mov` and asserts pure Thumb-1.

Proof (LLM vision, hard gate):
- Idle scratch2 f7000: title screen (was KONAMI logo loop to f20000).
- name_entry_caret f5220 (2 commits "AC") and f5400 (3 commits "ACF"): dashed
  write caret immediately after the last glyph, 8 px pitch - the U5 fix intact.
- Vision gate re-shot on build e371fd61: 85 rows, 10 changed shots re-read by
  vision (match_setup, komi_values x2, hcap_values x2, match_color,
  match_commits, match_ring, rankup3, repro_erase - "Yes" fits one row,
  dialog text complete); 75 byte-identical verdicts carried. crt_record f9500
  re-read by coordinator: "Name AA /Rank", "Total 0W 0L 0D" clean.

Gate cleanups from the pass-238 landing (all in this commit):
- `patches/dlg_width_cave.tsv` -> `patches/dlg_width_cave_hook.tsv` (code-hook
  stages are exempt from the text-index coverage gate by name); FROZEN_ORDER
  extended, dlg_width regions registered in docs/re/caves.tsv.
- probe_place.py / probe_stripw.py hand-rolled sys.path preambles removed
  (script dir is on sys.path already).

Verification: `python3 -X utf8 build.py` sha1 e371fd61b6bd9950fba57670a4668cee4a538be4;
`python3 -X utf8 tools/check.py` 682 passed (one test_session flake on first run,
green on re-run); `vision_tests.py --check` clean.
