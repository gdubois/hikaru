# Glossary - Hikaru no Go (GBA, JP) - English graphics finishing

Binding for every translator and reviewer. Agents propose additions in reports; only the controller edits this file.

## Rulings (asked of the user once; options and reasons in docs/decisions.md)
- Honorifics: **kept** (-san, -sensei, -kun). Name order: **Japanese** (family first), per v0.3.
- Romanisation source: **the v0.3 text patch** (decisions.md #2).
- Credits: **stay Japanese** where they are decorative kanji (decisions.md #8).
- Register / flavour: follow v0.3 wording; it is the source of every term below that v0.3 already translated.
- Abbreviations: full names and terms everywhere; redraw the art wider instead of shortening (the one exception is noted in the table).

## Style rules
- Punctuation map: 「」 -> "...", 『』 -> '...', ・・・ -> ..., ！？ -> !?, <more>.
- <voice notes per character, or point to docs/style-reference.md>

## Characters
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|

## Places
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|

## Items / skills / terms
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| 対局記録 | RECORDS | 64 px | drawn title of the archive screen (ROM 0x4FED74+0x4FEC74, two 32x16 blocks) | "KIFU" |
| 個別データ | DETAILS | 64 px | archive button, per-opponent stats (0x4FF7B4+0x4FF6B4) | "STATS" |
| 棋譜 | GAMES | 32 px | archive button, saved game-record list (0x4FF8CC) | "KIFU", "REPLAY" |
| 終了 | END | 32 px | archive button, leaves the archive (0x4FF9E4) - matches v0.3 text `End` | "EXIT", "QUIT" |
| 平仮名 | HIRA / GANA | 32 px | name-entry mode button, stacked two lines (label band y145-156) | "HIRAG.", "kana" |
| 片仮名 | KATA / KANA | 32 px | name-entry mode button, stacked two lines | "KATAK.", "kata" |
| 英数字 | A-Z / 0-9 | 32 px | name-entry mode button, stacked two lines - rephrased, "ALNUM" does not read at 5 px | "ALNUM", " alphanumeric" |
| 決定 | OK | 32 px | name-entry confirm button | "ENTER", "SELECT" |
| パス | PASS | 16 px | SELECT-bar tab (ROM 0x4F5C00) | "PS" |
| 終局 | END / GAME | 16 px | SELECT-bar tab, stacked (0x4F5B80) - v0.3 text says `End`, the drawn tab needs the noun | "ENDG", "OVER" |
| 投了 | GIVE / UP | 16 px | SELECT-bar tab, stacked (0x4F5B00) - v0.3 prose uses "resign", the tab reads plainer at 3 px caps | "RESIGN" (fits neither line), "QUIT" |
| 中断 | PA / USE | 16 px | SELECT-bar tab, stacked (0x4F5A80) - matches v0.3 `Pause` | "BRK", "SAVE" |
| 待った | UN / DO | 16 px | SELECT-bar tab, stacked (0x4F5A00) | "TAKE", "MULLIGAN" |
| 初手 | SET / UP | 16 px | SELECT-bar tab, stacked (0x4F5980) - free render of "first move"; the cell is inverted (white plate) | "1ST", "FIRST" |
| bar words (パス 終局 投了 中断 待った 初手) | PASS / END / RESIGN / PAUSE / UNDO / FIRST | 112 px | in-match SELECT-bar word strips, six 0x380 blocks at 0x4F5D4C+0x380k - one line, no stacking needed | "PS", "KIFU" |
| 名前変更 | RENAME | 96 px | options-screen label (BG atlas tiles, `docs/re/graphics.md` §Options labels) | "RENAME GAME" |
| バックアップ初期化 | ERASE DATA | 152 px | options-screen label, wipes the save - matches v0.3 text | "RESET", "DELETE SAVE" |

## Decisions from earlier batches
- 2026-11-21 archive screen: the four buttons + screen title above (chosen to fit the fixed 32/64 px art slots at the engine's 5-px font; "RECORDS" at scale 2 would be 82 px, so the title stays scale 1).
- 2026-11-22 name-entry mode buttons: full words, stacked over two lines at the 5x7 caps
  (button boxes measure 32x16 px, so one line holds 5 letters); 英数字 rephrased to
  A-Z / 0-9 rather than abbreviated.
- 2026-11-22 in-match SELECT-bar tabs: full words stacked over two lines in 3 px caps at
  pitch 4 (the cells are 16 px, so 4 letters per line); no abbreviations (decisions.md #10).
- 2026-11-23 in-match SELECT-bar words: the big word under the tabs is a separate baked
  strip per action, 112 px wide, so it takes the whole word in 5x7 capitals (no stacked
  abbreviations); words follow v0.3 prose (`pass`, `resign`, `End`, `Pause`) and the tab
  glossary above (`UNDO`, `FIRST`).
