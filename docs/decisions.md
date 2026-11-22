# Decisions

| # | Topic | Options considered | Ruling | Why |
|---|---|---|---|---|
| 1 | Target | Game 2 fresh translation / finish game 1 graphics / both | Finish **game 1** (Hikaru no Go, AHKJ) graphics on top of the v0.3 text patch | Text already done by ricbit/macmillan333; graphics are the gap |
| 2 | Names & terms | v0.3 patch vs fresh romanization | Adopt **v0.3 patch names** | Consistency with the existing text |
| 3 | Honorifics | keep / drop | **Keep** -san/-sensei etc. | Manga-style |
| 4 | Graphics text | all / selective / none | **All** redrawn to English | User pick |
| 5 | Approvals | gate / pre-approved | **Pre-approved**; report at end | User pick |
| 6 | Base revision | JP v0 / Rev 1 | **JP v0** (`a96299f5…3e65af`) | v0.3 patch is built for v0; Rev 1 is a 7.2 MB relayout the patch cannot apply to |
| 7 | Git identity | — | name `gdubois`, email `gdubois@localhost` | User gave name; no email |
| 8 | Keep-Japanese art | redraw all / keep branding+environment | Keep **in Japanese**: title logo (ヒカルの碁 GO!), brush-kanji name splashes, background signage/posters/props with decorative kanji. Redraw only interactive/load-bearing art (buttons, tabs, HUD, story cards) | Art value; upstream kept logo; title `start`/`option` already English - title screen needs no work |
| 9 | Small graphics labels (<= 32 px boxes) | tiny font / stacked full words / abbreviation | **Stacked full words** at the 5x7 caps, two lines, 2 px inter-line gap; rephrase where a word cannot split (英数字 -> A-Z / 0-9) | Box is 32x16 px: 5 letters per line; user rejected the wide line gap and abbreviations |
