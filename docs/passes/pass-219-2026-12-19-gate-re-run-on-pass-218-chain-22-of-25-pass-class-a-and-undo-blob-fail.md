## Pass 219 (2026-12-19): gate re-run on pass-218 chain 22 of 25 pass, class A and undo blob fail

Chain: build `b41a868f` (pass-218 full-stage chain: gfx_replay_label + the tree's stage edits),
battery re-shot green (25 kana pins match `tools/qa_kana.tsv`; the five stale `_gate8_*`
investigation crops were moved to `work/qa/gate8_archive/` - the battery's kana hunt scans the
whole shots dir and an unpinned leftover fails the gate forever). `check.py` 645 passed /
21 skipped on the tree that carries pass 216-218 + the memregion seam (pcbreak/rambp now share
`tools/memregion.py classify`; boundaries pinned by `tests/test_memregion.py`).

Manifest re-recorded on the new bytes (render pin `f10548167752`), 25 verdicts merged from
`work/qa/vision/verdicts.json` (model `omp-main-vision-2026-12-19`). `vision_gate.py check`:
22 pass, 3 fail:

- `crt_record`, `record_details` - class A header (open in the ledger above since 2026-12-16;
  the 2026-12-18 wave's 25/25 verdict did not survive a fresh read: the Total row renders
  column fragments where W / L / D ship as single glyphs).
- `beginner_page` - NEW: crushed one-tile glyph blob after UNDO at bottom right; JP slot is the
  drawn action-bar word 待った有. 5x crops in `work/qa/p178/judge/` (`beg_undo_en.png`,
  `beg_bottom_strip.png`) also correct the 2026-12-16 class-C beginner reads: GAME/SETUP is
  adjacent, not overlapping, and "WARHING" was a misread of UNDO + this blob.

Opened in the same ledger entry: the in-match bar's mid-word wrap (PA USE / UN DO / SET UP -
copy-rule violation, decision needed) and the title card's brushed 進藤 cartouche (logo-class
vs text scope question). Confirmed faithful, not defects: the match_tabs vertical side column
(6x vs the JP crop) and the freeplay_panel names (white, narrow).

The user-flagged bugs (name-entry 8-char limit, narrow name rendering, caret pitch, dialog
hyphenation, erase/rename plates, rendering bork) all read clean in this run's verdicts; none
of the three fails touches them.