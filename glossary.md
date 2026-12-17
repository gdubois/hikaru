# Glossary - Hikaru no Go (GBA, JP) - English graphics finishing

Binding for every translator and reviewer. Agents propose additions in reports; only the controller edits this file.

## Rulings (asked of the user once; options and reasons in docs/decisions.md)
- Honorifics: **dropped** (-san, -sensei, -kun stripped; user ruling 2026-12-08, decisions.md #3). Name order: **Western** (given first) everywhere, per `tools/shared/TRANSLATION-RULES.md` 2; v0.3's shipped Japanese-order strings get a bulk reorder pass (decisions.md #33).
- Romanisation source: **the v0.3 text patch** (decisions.md #2).
- Credits: **stay Japanese** where they are decorative kanji (decisions.md #8).
- Register / flavour: follow v0.3 wording; it is the source of every term below that v0.3 already translated.
- Abbreviations: the fitting ladder of `tools/shared/TRANSLATION-RULES.md` 1 - names: full, first-name-only, truncated + period; other UI strings: full term, dictionary-approved shorter rendering, truncated + period (decisions.md #32/#33 supersede ruling 9's blanket ban; shipped per-string font rulings 12/15/17/20 stand as shipped). The ladder governs engine-rendered text-table strings; drawn graphics labels follow `docs/reviewer-brief.md`'s ban instead - wider box, smaller cap, rewording (decisions.md #43).
- Full copy rules: `tools/shared/TRANSLATION-RULES.md` (**FINAL 14-rule set**, binding incl. shipped strings; this file is the game's dictionary, rules 3; myth-entity names stay romanised - rules 4).
## Style rules
- Punctuation map: 「」 -> "...", 『』 -> '...', ・・・ -> ..., ！？ -> !?; the full repertoire and the
  drawing font's hard glyph limit are `tools/shared/TRANSLATION-RULES.md` rule 11.
- Character voice: one English register per speaking character, held across every scene - rule 12 of the
  same file (ruled 2026-11-27).

## Characters
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| 佐為 | Sai | - | the ghost; 309 dialogue lines, the biggest voice in the game | "Sa-i", "Fujiwara" |
| ヒカル | Hikaru | - | title character; 進藤ヒカル = Hikaru Shindou (western order, decisions 33) | "Shindou Hikaru" |
| あかり | Akari | - | 藤崎あかり - Fujisaki Akari; honorific dropped (ruling 2026-12-08): `Akari`, never `Akari-chan` | bare "Fujisaki" in menus (the name field holds the player name) |
| アキラ | Akira | - | 塔矢アキラ - Touya Akira | |
| 進藤 | Shindou | - | Hikaru's family name; the title-screen brush kanji stays JP (decisions.md #8) | "Shindo", "Shindoh" |
| 塔矢 | Touya | - | Touya Akira; his father 塔矢行洋 is the Meijin | "Toya" |
| 名人 | Meijin | - | title used as a name for Kouyou Touya (塔矢行洋, western order per rules 2); romanisation matches the shipped line 3281 "Kouyou Touya" | |
| 加賀 | Kaga | - | Kaga of the shogi club | |
| 筒井 | Tsutsui | - | go-club president; 筒井公宏 = Tsutsui Kimihiro | "Tsitsui" - v0.3 really does ship that typo in one speaker tag (ROM 0x315e2d, fixed in `text/script.tsv` row 3078, pass 69) |
| 三谷 | Mitani | - | 三谷祐輝 = Mitani Yuuki | |
| 金子 | Kaneko | - | volleyball club | |
| 岸本 | Kishimoto | - | Touya's secretary; also the opponent name on record screens | |
| 平八 | Heihachi | - | 進藤平八 - Hikaru's father | |
| 市河 | Ishikawa | - | one dialogue line (docs/re/hikago/hikago.xml speaker tag) | |
| イノウエ | Inoue | - | one-off opponent of Heihachi, from Kutsuwa; honorific dropped | |

## Places
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| クツワ | Kutsuwa | - | town Heihachi beat Inoue in (0x31c5c3, 0x31c7ca) | |
| 海王中 | Kaio junior high | - | 海王 = Kaio; "打倒海王" = beat Kaio | "Kaiou" |

## Items / skills / terms

max = pixel-width budget of the drawn label in pixels; the target's address ranges live in `docs/text-index.tsv` (box/ranges columns).
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| 対局記録 | RECORDS | 64 px | drawn title of the archive screen (ROM 0x4FED74+0x4FEC74, two 32x16 blocks) | "KIFU" |
| 個別データ | DETAILS | 64 px | archive button, per-opponent stats (0x4FF7B4+0x4FF6B4) | "STATS" |
| 棋譜 | GAMES | 32 px | archive button, saved game-record list (0x4FF8CC) | "KIFU", "REPLAY" |
| 終了 | END | 32 px | archive button, leaves the archive (0x4FF9E4) - matches v0.3 text `End` | "EXIT", "QUIT" |
| 名前 (record banner line-1 label) | N | 1 glyph line | record banner header (script.tsv 0x68418): the runtime label slot draws EN one glyph per line, so rung-3 letters fit only one and the rule-3 final period wraps to the next line; deviation flagged in pass-180, undo to `Name` when the engine-side slot widen lands | "Name " (wraps: N line 1, stray `a` line 2), "N." (period wraps) |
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
| bar words (パス 終局確認 投了 中断 待った 初心者設定変更) | PASS / END GAME / RESIGN / PAUSE / UNDO / BEGINNER SETTINGS | 112 px | in-match SELECT-bar word strips, six 0x380 blocks at 0x4F5D4C+0x380k - one line, no stacking needed; words per ruling 10 | "PS", "KIFU" |
| 名前変更 | RENAME | 96 px | options-screen label (BG atlas tiles, `docs/re/graphics.md` §Options labels) | "RENAME GAME" |
| 欠け眼 | false eye | n/a (text table) | standard English Go term (rule 6 domain vocabulary); applied to all 14 欠け眼 rows in the retranslation wave (RT1 report 2026-12-15); v0.3's "fake eye" is non-standard, "fade eye" a typo | "fake eye", "fade eye" |
| 急所 | key point | n/a (text table) | shipped majority form (`Correct. It's a key point.` family, 0x2a08xx/0x7fc1xx rows); decision 50 rejected the b11 proposal `vital point` for term consistency | "vital point" |
| b11 wave-2 terms | true eye / tsumego / title match / cheat / warm up / count / divine move / Review Mode | n/a (text table) | RT3 b11 report 2026-12-15; true eye pairs with 欠け眼 false eye; 急所 stays key point per decision 50 | ad-hoc variants |
| Go terms, text table | ko / seki / ladder / net / snapback / oiotoshi / tsugi / atari / moku / yose / hane-connect | n/a | romanisation matches the shipped v0.3 corpus (text/script.tsv); binding across the whole retranslation wave (RT2 report 2026-12-15) | ad-hoc variants |
| ニギリ / にぎる | nigiri | n/a | recognised Go term - Sensei's Library "Nigiri" (keywords Go term / Rules), ja.wikipedia 囲碁用語, defined in-game at 0x2d9b9a; keep the term (rule 6), JP verb usage nominalised: "I'll do the nigiri."; match-setup pad paints NIGIRI; user ruling 2026-12-17 (decisions 52) supersedes the P5 "take it" renderings and tone-review's verb-jargon "I'll nigiri." | "take it", "I'll nigiri." (verb use), "guess the stones" |
| 先手 / 後手 | sente / gote | n/a | as shipped (script.tsv: 17/10 rows) | "first move" etc. as term translations |
| 三々 / 星 / 小目 | 3-3 / star / 3-4 | n/a | as shipped (script.tsv) | "hoshi" etc. |
| 序盤 / 中盤 / 終盤 | opening / middlegame / endgame | n/a | as shipped (script.tsv) | "early/mid/late game" |
| 鶴の巣ごもり / 捨て石 / 布石 / 逃げ道 / 地合分析 | crane's nesting / sacrifice stone / opening stones / escape route / territory analyzer | n/a | no v0.3 precedent (term absent from shipped corpus); standard Go English, ruled by controller 2026-12-15 from the RT2 report | "crane nest", "fu" for fuseki, "connection" for ツギ |
| バックアップ初期化 | ERASE DATA | 152 px | options-screen label, wipes the save - matches v0.3 text | "RESET", "DELETE SAVE" |
| 自動 | AUTO | 32 px | match-setup toggle, top row (0x4EB1EC) | "AUTOMATIC" |
| 設定 | SETUP | 32 px | match-setup top row (0x4EB0EC) and link-menu title half (0x4F30BC) | "SETTINGS" (41 px, fits nowhere here) |
| 演出 | FX | 32 px | match-setup ON/OFF toggle for presentation effects (0x4EAABC) - no v0.3 wording for it; one cell, the 30 px box cannot hold "EFFECTS" (41 px) | "EFFECTS", "EF-FECT", "SOUND" |
| 九路盤 | 9X9 / BOARD | 64 px | match-setup board size, two OBJ cells: the value 九 (0x4E6A74) then the fixed 路/盤 column (0x4E6634); v0.3 `9x9`, `board` | "9x9 BOARD" in one run |
| 黒番 | BLACK | 32 px | match-setup label by the stone ring (0x4E729C); v0.3 `Black` | "BLACK'S TURN" |
| 五目半 | 5.5 / KOMI | 32 px | match-setup komi - the big 五 is the digit five, so "5.5" (0x4EA474); the 16 px 目半 column takes "KOMI" in the 3 px set (0x4E9CF4); the other digits of the ring family read the same way - 3.5 / 4.5 / 6.5 / 7.5 (0x4E9FF4 / 0x4EA274 / 0x4E9DF4 / 0x4E9AF4) - and a negative komi is spelled by the 逆 cell next to it, see below; v0.3 `komi` | "5.5 KOMI" in 5x7 caps (27 px, will not fit), "POINTS" |
| 初心者設定 | BEGINNER / SETUP | 96 px | match-setup bottom row: BEGINNER is one run across 初心+心者 (0x4E96DC +0x300), SETUP its own cell (0x4E95DC); v0.3 `beginner` | "BEGIN/NER", "NEW USER", "BEG." |
| 置き石 | HANDICAP | 48 px | match-setup bottom row, handicap stones (0x4E9434 +0x180, one run stored right-to-left); v0.3 `handicap` | "STONE PLACEMENT" |
| 手合割 | HANDICAP | 64 px | the handicap pad's title 手合割設定 in the ring centre: `HANDICAP` over `SETUP` in the run 0x4EB8D4+0x200, both 16x16 定 copies (0x4EB854+0x80, 0x4EBAFC+0x80) blanked - ruling 25; v0.3 `handicap` | "HANDICAP SETTING" (94 px on one line), "HCAP" |
| 無 | NONE | 32 px | match-setup value cell, no handicap (0x4E9234); also the no-komi value cell 0x4EA694, where the pair with the コミ column reads "KOMI NONE", and the pads' no-stone tile 0x7F1820, where the kanji's stone disc is cleared away; v0.3 `None` | "NIL", "0" |
| 逆 | - (minus) | 16 px | komi sign cell 0x4E9A74: the ring reads "-3.5" / "-6.5" / "-7.5" across sign + digit + the KOMI column | "REV", "REVERSE", "NEG" |
| 子 (handicap tail) | STONES | 32 px | the ring's handicap tail: 置+子 painted as one run 0x4E8104+0x100 so the value reads "9 STONES"; the bottom-row word 置き石 is HANDICAP above | "STONE", "HCP" |
| 対局 | GAME | 32 px | match-setup button, starts the match (0x7EF0A0); v0.3 `game` | "MATCH", "PLAY" |
| 開始 | START | 64 px | match-setup button under 対局 (0x7EF1A0) | "BEGIN" |
| 通信設定 | LINK / SETUP | 64 px | link-cable menu title, two 32 px cells (0x4F31BC, 0x4F30BC) - v0.3 has no wording for the menu | "MULTIPLAYER" (77 px), "COMM." |
| 接続 | CONNECT | 64 px | link-cable menu button (0x4F32D4) | "LINK UP" |
| 自宅へ戻る | RETURN HOME | 80 px | link-cable menu button (0x4F36FC +0x280, one run right-to-left) | "BACK", "HOME" |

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
- 2026-11-23 match-setup / link-menu labels (pass 23): the baked OBJ cells are 16-80 px
  wide. A word is never broken mid-word: it takes one cell, or a contiguous run of cells
  (九路盤 -> 9X9 + BOARD at the JP's own break, 初心者 -> BEGINNER across the 初心/心者
  run beside SETUP), or the 3 px set at pitch 4 when the cell is only 16 px wide
  (目半 -> KOMI, the same fit the SELECT-bar tabs use). 演出 -> FX and 通信設定 -> LINK
  SETUP because v0.3 has no wording for them and "EFFECTS" / "MULTIPLAYER" measure past
  the cell (see `docs/re/multiplayer.md`, "Painted (pass 23)"). No glossary row for
  OFF/ON (Latin already) or the 「Rank」 plate letters (shared illustration tileset,
  left unpainted).
