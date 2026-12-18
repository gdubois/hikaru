## Pass 213 (2026-12-18): the WARN stack becomes one line and the TERRITORY garble was a stale shot

- **Ticket**: the 2026-12-18 vision gate (judge_batch vision + coordinator read of
  work/qa/shots/beginner_page_en.png and the zooms) flagged two beginner-page labels:
  gfx.match.begterr (0x4ED07C+0x200, canvas (160,24)+(192,24)) read as a corrupted
  string, and gfx.match.begwarn (0x4EF3A4+0x400, canvas (208,72) 32x64) rendered as a
  mid-word WARN / ING stack.
- **Reproduction, pre-fix**: cold route tools/routes/beg_page.txt (the page is settled by
  f13000) under WSL mgba on the JP base, on a scratch of the JP base + the current
  patches/gfx_begpage.tsv rows, and on that scratch + the cap7 -> beg_oam -> ring_oam code
  chain. Region crops at f013400, md5 of the crop bytes:
  - TERRITORY box (156,20)-(228,44): JP base ec9239efda (地合表示 legible); current rows
    and hooked chain both 110662a722, reading TERRITORY left-to-right across the two cells;
    the 12-18 gate shot f6939a3997 reads the cells as ORY / TERRI halves (the zooms read it
    "~STORYMEMR?"). The halves shape is exactly a right-to-left glyph run: a painter that
    drew the word into the canvas right-to-left puts TORY in the left cell and TERRI in the
    right. The current painter draws left-to-right and its row bytes decode to a centred
    left-to-right TERRITORY (work/gfx/p213/terr_stage_decode.png), so the gate shot predates
    the fix - a stale artifact, not a live stage-row defect. The stage row is byte-identical
    after the repaint pass below (the painter reproduces it unchanged).
  - WARNING chip (200,68)-(240,140): current rows, hooked chain and the 12-18 gate shot all
    9a86889e70 - the live defect is real: one 4 px WARN / ING stack, a mid-word break.
- **WARNING decision (fitting ladder, TRANSLATION-RULES rule 1)**: rung 1, the full term,
  has no legible fit in the 32 px value row: 5x7 = 41 px and the 4 px set = 34 px overflow,
  and the 3 px set that does fit (27 px) is the art the 2026-12-16 battery read as crushed
  slivers with an H-shaped N (pass 179). Rung 2, a shorter dictionary-approved rendering:
  glossary.md has no WARNING entry. Rung 3: the intelligible abbreviation WARN (rule 17's
  rung before bare truncation, so no period - WARN is a word, not a letter cut), drawn in
  the 5x7 cap family at the OFF chip's own size (ruling 35 sibling match): 23x7 body in the
  32x16 chip, one horizontal line in the OFF value row (canvas rows 28..43), ruling 20's
  placement kept. Not a new doctrine ruling - the ladder and ruling 20's horizontal placement
  both stand; only the string shortens - so this entry carries the decision, decisions.md
  is untouched. The pass-179 stack is deleted, not re-pinned.
- **Changed**: tools/gfx_begpage.py - the 警告 record becomes ("WARN",) at font 5, the
  module docstring and record comment carry the ladder arithmetic; patches/gfx_begpage.tsv
  regenerated through the painter (python3 tools/gfx_begpage.py <JP> --tsv ... --scratch):
  exactly one row changes, 5174180 (the WARNING canvas); the terr row 5165180 and all
  fifteen other rows are byte-identical to the previous stage (composition rule: every
  untouched pixel of every other canvas stays identical).
- **Proof, post-fix**: scratch work/gfx/p213/scratch.gba (painter --scratch) and
  work/gfx/p213/scratch_hook.gba (same + the three code-hook TSVs in apply order); cold
  route f13400 under WSL. Region md5s: TERRITORY 110662a722 (unchanged, reads TERRITORY);
  WARNING 442667316f (was 9a86889e70), crop work/gfx/p213/post_warn.png reads a single
  legible WARN line beside the OFF chip - no stack, no clip. Crops and md5s above are the
  before/after pair; the coordinator's re-shoot + tools/vision_gate.py re-judgement is the
  on-screen gate after commit.
- **Tests**: tests/test_gfx_begpage.py - the stack-pinning test_warning_reads_as_two_stacked_lines
  is replaced by test_warning_is_one_legible_line_that_fits_the_chip (one WHITE ink band,
  7 px tall, 23 px wide, inside rows 28..43, no edge-column ink, record lines == ("WARN",));
  new test_territory_reads_left_to_right_across_both_cells compares the stage row's WHITE
  pixels against an independent centred 5x7 render of TERRITORY in the 64x16 cell - a tile
  slip or a right-to-left glyph run (the stale-shot bug class) breaks the equality.
  8 passed under WSL (python3 -X utf8 -m pytest tests/test_gfx_begpage.py).
- **Index**: docs/text-index.tsv gfx.match.begwarn en column WARNING -> WARN and the note
  carries the ladder outcome; gfx.match.begterr note carries the stale-shot reproduction.
  Statuses and ranges unchanged (both stay painted); tools/textindex.py --check clean,
  --md regenerated. docs/status.md Resume bullet left uncommitted for the coordinator fold.