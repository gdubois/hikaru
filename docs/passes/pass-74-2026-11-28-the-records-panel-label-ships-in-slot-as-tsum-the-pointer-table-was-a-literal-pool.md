## Pass 74 (2026-11-28): the RECORDS panel label ships in-slot as `Tsum`; the "pointer table" was a literal pool

### Scope
ArtHunt's shipped-screen sweep flagged the RECORDS panel stat label `Tmg.` (upstream v0.3 copy)
as an unintelligible fragment next to `Comp.` - rule 17 (shared `TRANSLATION-RULES.md`, this
session's rewrite `a63c609`: abbreviations must be meaningful, never typo-fragments).

### What the probe found
- The RECORDS panel labels do **not** run through a pointer table at runtime: the routine at
  `0x01BB40-0x01BC36` inlines each label as a **fixed byte-count copy through its own literal
  pool** (`ldr r0,[pc,#..]; ldm r0!,{r2,r3}; stm r1!`). The `text/script.tsv` "pointer column"
  entries `0x1bc88-0x1bca8` for the 0x68418-0x68454 block ARE that literal pool - it happens to
  sit right behind the function. `0x1bc9c` is the 詰碁正解 slot's pool entry.
- The row's headroom column was `5` (glyph count, not bytes; JP string is 8 bytes and the slot
  runs to the next slot at `0x6844c` = 12 bytes), so `Tsum.` took `tools/text2.py`'s repoint
  path to the free area. The repointed slot then rendered as **`ts`**: the fixed-count pool copy
  plus formatter cannot read a label relocated out of its record (the repoint also left JP tail
  bytes `b3 89 f0` at `0x68449`). Evidence: step-watch of the WRAM line at `0x0200E037`
  (written whole at f7945 by the copy at `0x060DEE` from the IWRAM stack buffer, filled per-label
  by the routine above; disasm `0x01BB40-0x01BC50`).
- The render segment (label + `  0%`) clips at the JP layout width: JP `詰碁正解` is 4 glyphs and
  `Tsum.` (5) silently loses the `%` (WRAM holds `Tsum.  0%` intact - a pure draw-window clip).
  `Comp.` keeps its `%` because it is the line's last segment.
- Fix is one TSV row: `0x68444` field `5 -> 12`, copy `Tsum.` -> `Tsum` (4 glyphs, intelligible
  stem of the glossary term `tsumego`, matches the JP label's width). Now it ships **in place**
  like its siblings (`W/L/D/Comp.`), no repoint, no free-area bytes, label + `0%` fully rendered.

### Softlock report (user, 2026-11-28) - not reproduced on the English build
- New routes `tools/routes/p74_all.txt` (change EVERY freeplay-setup value: handicap, komi,
  board, FX - commit each - then start), plus the `p74_sel/t1/t2/t3/t5/v1/wrap` family used to
  walk the ring: the game reaches a live 9x9 game and stays live at f30000; the SELECT menu
  opens and Cancel works (`work/qa/p75soft/strip.png`). No hang, English build. The bug stays
  open pending the user's exact steps (which value, which mode).

### Ship + gates
- `text/script.tsv` row 105: `0x68444 12 詰碁正解 Tsum 0x1bc9c`.
- Shared bump `3ba6200 -> a63c609` (rule 16 pill-centring, rule 17 abbreviation wording - both
  already pushed to `origin/main`; rule 16 drove `../hikaru2`'s rules-value plate pass).
- Build `8b40f361…` sha1: jp_left 0 runs, compliance 0 violations, `check.py` 180 passed 6 skipped,
  smoke clean, battery re-run on this sha (see the Resume block's battery line - the
  `crt_record/record_games/record_details` rows move by design).
- Proof shots: `work/qa/p75c/records3.png` (broken `Tsum.` 5-glyph, no %), `work/qa/p75d` WRAM
  dump, `work/qa/p75f/r3.png` (4-glyph scratch test), `work/qa/p75g/row_f010400.png` (final,
  `Tsum  0%` + `Comp.  0%`).
- Gotchas added to `docs/skill-gotchas.md`: literal-pool masquerading as a text pointer table;
  fixed menu segments clip at the JP glyph width.
