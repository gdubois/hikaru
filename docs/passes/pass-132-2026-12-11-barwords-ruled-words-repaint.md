## Pass 132 (2026-12-11): barwords ruled-words repaint

## What the user raised

The match_tabs blue panel read "FIRST" where the JP base reads 初心者設定変更. MatchTabsSource
(recon, read-only) settled the verdict: (a) the EN wording is wrong - "FIRST" translates the
*tab name* 初手, while the panel's baked JP word is 初心者設定変更. The pass-131 note
("runtime-composed, absent from every stage TSV") was wrong in both halves: the JP string is
absent from text sources because it is baked art, and the EN word ships in a reviewed stage.

## Sources pinned

- JP: six baked 0x380 B 4bpp chunky strips at 0x4F5D4C + 0x380k (k=0..5), copied verbatim to
  OBJ VRAM 0x10500; block 5 = 0x4F6ECC..0x4F704B. Reach: action-menu node table 0x2CDB30.
  Full evidence chain in docs/re/matchtabs-panel.md.
- EN: `tools/gfx_barwords.py` WORDS -> `patches/gfx_barwords.tsv` rows at WORD0+0x380k;
  row 0x4F6ECC (5205708) carried "FIRST"; row 0x4F60CC (5204812) carried "END".

## Ruling already on the table
decisions.md #10: blue bar carries the full action names PASS, END GAME, RESIGN, PAUSE, UNDO,
BEGINNER SETTINGS. Both shipped deviations ("END", "FIRST") violated an existing ruling; the
glossary's own 初手 row bans "FIRST" outright. Root cause: glossary line 58 and compose.md
§(a) labelled the six strips by *tab name* instead of the panel word (graphics.md in-match
table), and pass 17 picked words from that mislabel.

## Change

- `tools/gfx_barwords.py`: WORDS = PASS / END GAME / RESIGN / PAUSE / UNDO / BEGINNER
  SETTINGS. Fit at 5x7 caps gap 1: END GAME 47 px, BEGINNER SETTINGS 101 px, both <= 112.
- `patches/gfx_barwords.tsv` regenerated: rows 1 and 5 change; rows 0, 2, 3, 4 byte-identical.
- Docs corrected: glossary.md:58 (panel words + ruling pointer), compose.md §(a) block labels
  (終局確認 / 初心者設定変更), text-index.tsv gfx.barwords row (JP + EN columns).
- `docs/re/matchtabs-panel.md` landed with the recon findings; status in-flight bullet
  retracts the runtime-composed note.

## Verification

- `pytest tests/test_gfx_barwords.py` -> 1 passed (test derives expectations from WORDS;
  no test edit needed).
- `tools/textindex.py --check` -> 105 rows, 7 statuses, clean.
- `build.py` -> build sha1 4d5a3dac965ed7359355af3bc978e1437c1686aa (stage row in build before
  commit, per the stage-TSV ruling).
- 6x vision on the built ROM: f21900 reads BEGINNER SETTINGS centred and unclipped; f16700
  reads END GAME; f18000 still reads RESIGN (untouched row renders as shipped).