# Tone & cohesion review — all shipped English text

**Date:** 2026-12-07 · **Mode:** read-only review; no text file was edited.
**Corpus:** `text/script.tsv` (3518 strings), `text/untranslated.tsv` (96), the EN column of
`text/compliance.tsv`, and the drawn-label strings named in `docs/text-index.tsv` (shipped/painted).
**Standards:** `glossary.md`, `tools/shared/TRANSLATION-RULES.md` (rule numbers below are the file's
own `## N` headings: 1 fitting ladder, 2 name order, 3 one dictionary, 6 settled domain vocabulary,
7 honorifics, 8 typos, 9 mixed-case sentences, 10 consistency, 12 one register per character,
17 meaningful abbreviations), `docs/decisions.md` 32/33/34.

Every finding below was re-verified against the TSV row in this pass (offset, JP, EN, max_len).
Lengths count `↓` (the break marker) as 1 byte; `max_len` = script.tsv column 2. Where a proposal
exceeds its slot, the width note says what to verify — the pass-101 relocation mechanism
(pointer encoding proven, 4-byte-aligned destinations) is the fallback for anything that will not
fit in place.

## Summary (ranked by user visibility)

| ID | P | Offset(s) | One line |
|----|---|-----------|----------|
| A1 | P1 | 0x2faeb9 | Tutorial teaches the wrong button: Ж where JP says Ё |
| A8 | P2 | 0x2ccf1e–0x2ccf8f (+dialogue) | Honorifics dropped on the opponent-select screen; -chan kept one row over |
| C1 | P2 | 0x2cd0cd | 塔矢行洋 rendered "Koyo"; patch and glossary say Kouyou |
| A2 | P2 | 13 rows + 0x2c4777 | "Correct. It's key point." — missing article, 14 rows |
| A3 | P2 | 11 rows | Typo/grammar cluster (her→here, surrouding, transfered, …) |
| A7 | P2 | 0x67a10 | Same JP as "Analyzing" rendered "Evaluating"; term collides with 目算中です |
| A9 | P2 | 5 rows | "15moku" vs "0 moku" spacing inside one answer list |
| A10 | P2 | 3 rows | "ji" jargon in the counting lesson that teaches "territory" |
| A4/A5 | P2 | 0x2ecea6, 0x2ecfd6 | Garbled word order; mistranslated tsumego explanation |
| A6 | P2 | 0x2fc734, 0x2fc785 | "PressЁ"/"PressЖ" missing space (sibling ships "Press Ё.") |
| A17 | P3 | 0x6708c | "Cannot play at kou" — ungrammatical HUD popup |
| A13 | P3 | 0x68444, 0x67350, 0x67a6c | "Tsum"/"Res" without periods beside "Comp."/"Hd." |
| A12 | P3 | 8 rows | Lowercase "go" as the game name vs "Go is …" |
| A14 | P3 | 11 rows | Speaker tag "M.Sis" — the only abbreviated tag |
| A15 | P3 | 0x672f8, 0x67a5c, 0x2fc7a9 | "7\|3" pipe coordinates vs lessons' "3-3" hyphens |
| A18 | P3 | 0x2dd26b, 0x2dd278 | Scoring screen "pts" vs patch-wide "moku" |
| A19 | P3 | 0x7fc713 | 地合表示 "Evaluated" breaks the 表示="Show X" class |
| A11 | P3 | 0x2d981b | "teban" jargon; next line teaches "turn" anyway |
| A16 | P3 | 0x2dd5d8 | Missing terminal period |
| B1–B5 | P3 | 5 rows | Voice/fidelity: pity vs frustration, "wasn't handicap", … |
| C2 | P3 | 0x2c4777 vs 0x2ff0d3 | "tiger mouth" vs "tiger's mouth" |

---

## A. Rule violations

### A1 (P1) — Tutorial teaches the wrong button: 0x2faeb9
- JP: `正確な地合が知りたいときはЁを押して確認しなきゃダメだぜ。` (40)
- EN now: `Use Ж when you want an↓accurate report.`
- EN proposed: `Use Ё when you want an↓accurate report.` (same length — fits in place)

The JP says Ё; the EN says Ж. Within this same tutorial the mapping is established twice:
0x2faa5d `地合分析からいこうか。↓Ёを押してみてくれよよ` → `First, territory analyzer.↓Press Ё.`
and 0x2faacf `じゃあ次はヒントだな。↓Жを押してみろよ` → `Next is hint. Press Ж.`
So Ё = territory analyzer, Ж = hint — and this row (JP: 正確な地合が知りたいときは**Ё**を押して,
"when you want an accurate territory report") tells the player to press the *hint* button.
The player is misdirected in the controls tutorial; the two features do different things.
Rule 8 (wrong token is a typo-class defect) + rule 3 (the dictionary already fixed Ё=analyzer).
Width: same byte length, fits in place. Confidence: high — the JP glyph is explicit and the
sibling rows pin the mapping.

### A2 (P2) — "Correct. It's key point." missing article, 13 rows (+1 variant)
Rows (all JP `正解です。↓ここが急所で`, max_len 25, EN 24):
0x2b6157, 0x2b6457, 0x2b7107, 0x2b73f7, 0x2b76e7, 0x2b92e7, 0x2bb4f7, 0x2bf527,
0x2c2d37, 0x2c3007, 0x2c3567, 0x2c4237, 0x2c49e7.
- EN now: `Correct. It's key point.`
- EN proposed: `Correct. It's a key point.`

The article form is the shipping class: the two-line siblings already ship as
`Correct. It's a key point.↓If W plays here,` (0x7fbf5e and ~10 more rows in script.tsv and
untranslated.tsv), so the string content is proven; only the single-line popup rows dropped the
"a". These popups fire on every correct tsumego answer — the most-repeated broken grammar in
the patch. Rule 8 + rule 10.
Width: +2 bytes → 26 vs max_len 25. Sibling evidence says max_len is not a hard read cap for
these pools ("1-5.Win & Loss", 14 bytes, ships in a max_len-13 slot at 0x2d549c), and the pool
gap after 0x2b6157 is ~768 bytes — but verify the popup wrap on screen; if it truncates,
relocate per the pass-101 mechanism.
Variant row 0x2c4777 (JP `正解です。↓ここのカケツギが眼形の急对所で`, max_len 41, EN ≈39):
`Correct. This tiger mouth is↓key point.` → `Correct. This tiger mouth is↓a key point.`
(+2 = 41, fits exactly if ↓ counts as 1 byte; verify, else relocate. The "tiger's" unification
is C2, separate.)

### A3 (P2) — Typo/grammar cluster, 11 rows (rule 8)
All fit in place as noted.

| Offset | max_len | EN now | EN proposed | Width |
|--------|--------|--------|-------------|-------|
| 0x2b8d4a | 27 | `B can play her and kill W.` | `B can play here to kill W.` | 26=26 ✓ |
| 0x2d7fc0 | 68 | `…by surrouding them with your↓stones.` | `surrounding` | +1 ✓ |
| 0x2e511f | 46 | `Pay attention to not↓accidentaly make sekis.` | `accidentally` | +1 ✓ |
| 0x2e6299 | 38 | `Then black ataris the 2↓white stone.` | `…2↓white stones.` | +1 ✓ |
| 0x2ee1cb | 44 | `However white plays here↓instead of defends.` | `However White plays here↓instead of defending.` | +1 ✓ |
| 0x2fac13 | 36 | `Try using it on various↓occations.` | `occasions` | +1 ✓ |
| 0x2f5290 | 65 | `…clash in persuit of↓territory.` | `pursuit` | +1 ✓ |
| 0x2fcbdf | 65 | `…Being too↓aggresive, the stone is↓isolated.` | `aggressive` | +2 ✓ |
| 0x2fcffd | 26 | `that's the basic of yose.` | `that's the basis of yose.` | +1 ✓ |
| 0x2fc756 | 37 | `B 32m-W 19m-Komi↓5.5m-LosingBy 7.5m` | `…↓5.5m-Losing By 7.5m` | 35→36 ≤ 37 ✓ |
| 0x7fb9bf | 34 | `Meijin "An energy is↓transfered.` | `transferred` | +1 ✓ |

Notes: 0x2b8d4a "her" is "here" (JP 黒がこう打ち、白は死にます — "Black plays here, White
dies"). 0x2ee1cb's `white`→`White` rides along with the queued W/B/notation pass (see
"Already owned"); the grammar fix stands alone. 0x2fc756 is the live territory-analysis HUD —
the missing space in "LosingBy" is visible every time the analyzer is open. 0x7fb9bf is in
untranslated.tsv.

### A4 (P2) — Garbled word order: 0x2ecea6
- JP: `ここで、黒は逃げてはいけません。黒石をここに打つのです。` (39)
- EN now: `Black instead of escapes,↓plays here.` (34)
- EN proposed: `Black must not escape.↓Black plays here.` (35 ✓)

The JP says "Black must not run here; it is the black stone that plays here." The EN is
ungrammatical and inverts the emphasis. Rule 8.

### A5 (P2) — Mistranslated explanation: 0x2ecfd6
- JP: `実は白三子は逃げることができません。では、なぜ逃げられないのか考えてみましょう。` (42)
- EN now: `Actually, no. Let's think↓about why not.` (36)
- EN proposed: `White's 3 stones can't↓escape. Let's think why.` (39 ✓)

The EN drops the entire first sentence ("the 3 white stones cannot escape") and "why not"
does not mean "why they can't escape". This is the setup line of a teaching block — the
learner loses the premise. Rule 8. (Avoids a bare "3W" token so it stays clear of the queued
W/B pass.)

### A6 (P2) — "PressЁ"/"PressЖ" missing space: 0x2fc734, 0x2fc785
- JP both: `Ё/Жを押してください` (8)
- EN now: `PressЁ` / `PressЖ` (6)
- EN proposed: `Press Ё` / `Press Ж` (8 = max_len ✓ exact: "Press" 5 + space 1 + glyph 2)

The sibling 0x2fb7d0 ships `Press Ё.` **with** the space, and 0x2fb064/0x2fb2a9 read
"Press ЗИ …"/"Press ЙК …" with spaces. Rule 8 + rule 10.

### A7 (P2) — "Evaluating" duplicated and colliding: 0x67a10
- JP: `地合分析中です` (11) — EN now: `Evaluating` (10)
- EN proposed: `Analyzing` (10 ≤ 11 ✓; identical to 0x6707c, zero width risk)

Three rows carry the JP `地合分析です`: 0x6707c and 0x2fc747 ship `Analyzing`; 0x67a10 ships
`Evaluating`. Worse, `Evaluating` is already the rendering of a *different* JP, `目算中です`
(0x67024) — two distinct engine states would display the same word, and one state displays two
words. Rule 3 (one dictionary) + rule 10. The 2-of-3 majority plus the collision make
`Analyzing` the clear fix.

### A8 (P2) — Honorifics dropped on the opponent-select screen (and in dialogue)
Rule 7 + glossary: "Honorifics: **kept** (-san, -sensei, -kun)" (glossary line 6) and
"`Akari-chan` keeps the honorific (style ruling)" (line 21). The policy is visibly applied
elsewhere — Sai says `Akari-chan` in 15+ rows, Heihachi's rival is `Inoue-san` (0x31c5c3,
0x31c7ca) — so the drops below are drift, not style.

The opponent-select prompt block, one screen, 16-byte slots (pointers 0x2cd380–0x2cd410):

| Offset | JP | EN now | EN proposed | Fits |
|--------|----|--------|-------------|------|
| 0x2ccf1e | ヒカル君ね？ | `Hikaru?` | `Hikaru-kun?` | 11 ≤ 16 ✓ |
| 0x2ccf3c | 筒井君ね？ | `Tsutsui?` | `Tsutsui-kun?` | 12 ✓ |
| 0x2ccf47 | 三谷君ね？ | `Mitani?` | `Mitani-kun?` | 11 ✓ |
| 0x2ccf52 | 加賀君ね？ | `Kaga?` | `Kaga-kun?` | 9 ✓ |
| 0x2ccf5d | アキラ君ね？ | `Akira?` | `Akira-kun?` | 10 ✓ |
| 0x2ccf6a | 岸本君ね？ | `Kishimoto?` | `Kishimoto-kun?` | 14 ✓ |
| 0x2ccf75 | 平八さんね？ | `Heihachi?` | `Heihachi-san?` | 13 ✓ |
| 0x2ccf82 | 金子さんね？ | `Kaneko?` | `Kaneko-san?` | 11 ✓ |
| 0x2ccf8f | 塔矢名人ね？ | `Touya?` | `Meijin Touya?` | 13 ✓ |
| 0x2ccf2b | あかりちゃんね？ | `Akari-chan?` | — (kept ✓, proves the class) | |

One screen, ten rows: one keeps its honorific, nine drop theirs (-kun ×6, -san ×2, the Meijin
title ×1). This screen is seen at every match setup.

Dialogue drops (representative; the pass must be bulk):
- 0x27289e JP `３組の三谷くんでしょう。` → `…it's Mitani in class 3.` → `…it's Mitani-kun in class 3.` (EN 58→62 ≤ JP 81 ✓)
- 0x272c30 JP `塔矢くん！？` → `Aren't you↓Touya?` → `Aren't you↓Touya-kun?` (21→25 ≤ 31 ✓)

Scope: 104 script.tsv rows carry 君/さん/ちゃん/名人 in the JP column (君 30, さん 22,
ちゃん 23, 名人 46, overlapping; 名人 is often already kept as the "Meijin" tag, so the audit
is per-row, not mechanical). **Not queued:** pass 69 closed the name-order bulk pass only;
nothing in `docs/status.md` owns honorific restoration — it needs a queue entry.

### A9 (P2) — "moku" spacing inconsistent inside one answer list (rule 10)
The counting-quiz answer list mixes both forms on one screen:
- with space (keep): `0 moku`…`9 moku` — 0x2d7f64, 0x2d7f6b, 0x2d7f72, 0x2d7f79, 0x2d7f80
- without space (fix): 0x2d7f87 `15moku` → `15 moku` (7 = max_len 7 ✓ exact)
  0x2d7f8e `16moku` → `16 moku` (✓), 0x2d7f95 `20moku` → `20 moku` (✓)
- score labels: 0x2dd22e `Black 25moku` → `Black 25 moku` (13 = max_len 13 ✓ exact);
  0x2dd23b `White 16moku` → `White 16 moku` (✓ exact)

The prose class is spaced ("black has 3 moku", "komi 5.5 moku", 40+ rows); the unspaced five
are the outliers, three of them on the same answer list as the spaced five. Rule 10.

### A10 (P2) — "ji" jargon in the lesson that teaches "territory" (rules 6, 10)
The counting lesson translates 地 as "territory" everywhere except three rows that leak the
Japanese word undefined:
- 0x2d62b8 (JP 63) `To count ji, count↓surrounded intersections,↓not the stones.` →
  `To count territory, count↓surrounded intersections,↓not the stones.` (62 ≤ 63 ✓)
- 0x2d640f (JP 37) `Next, how to count ji on the↓edges.` → `Next, counting territory↓on the edges.` (30 ✓)
- 0x2d6566 (JP 39) `Next, how to count ji on the↓corners.` → `Next, counting territory↓on the corners.` (33 ✓)

Same lesson: 0x2d620f `…surround some↓territory for black.`, 0x2d55a5/0x2d61d0 `more
territory wins`. Rule 6 (settled domain vocabulary) + rule 10.

### A11 (P3) — "teban" leak: 0x2d981b
- JP: `囲碁では打つ順番のことを手番といい` (27) — EN now: `The order is called teban.` (26)
- EN proposed: `The order is called↓a turn.` (27 = max_len ✓ exact)

The very next row (0x2d983e, an EN-only addition) teaches `black's turn … white's turn`, and
the tutorial class is "turn" throughout (0x2d9893 `A game begins at black's↓turn.`,
0x2d9ae7 `it's white's turn↓next`). Introducing the Japanese term with no value, then defining
the English one, is pure noise. Rules 6 + 10.

### A12 (P3) — Lowercase "go" as the game name, 8 rows (rules 6, 10)
Capitalized class already ships: `Go is no child play` (0x272ea2), `1.Go is?` (0x2d541c),
`Go is a 2-player game` (0x2d5570). English Go literature always capitalizes the game name.
Lowercase noun instances to capitalize (zero width change):
0x2757cd `good at go` → `good at Go`; 0x27ac5b `good at go` → `good at Go`;
0x277c71 `join the go club` → `join the Go club`; 0x2d61d0 `In go, the player` → `In Go, the player`;
0x2ee319 `makes go so fun` → `makes Go so fun`; 0x301d30 `But go is really fun!` → `But Go is really fun!`;
0x3130fb `But go is still fun!` → `But Go is still fun!`; 0x7fb04f `good↓at go, right?` → `good↓at Go, right?`.
The bulk pass should regex `\bgo\b` over the EN column and judge each hit (the verb "go" stays
lowercase). Also worth a glossary row: 碁 → "Go" (capitalized as the game name).

### A13 (P3) — Abbreviation periods: 0x68444, 0x67350, 0x67a6c (rule 17, 10)
Rule 17: "A period is an abbreviation marker, never decoration." The record screen's own class
has periods (`Comp.` 0x68454, `%s Hd.` 0x67b64); these three don't:
- 0x68444 詰碁正解 (JP 12) `Tsum` → `Tsum.` (5 ✓)
- 0x67350 `%s中押し勝ち` (JP 7) `%s+Res` → `%s+Res.` (7 = max_len ✓ exact)
- 0x67a6c 中押し (JP 4) `Res` → `Res.` (4 = max_len ✓ exact)

### A14 (P3) — Speaker tag "M.Sis": 11 rows (rule 10)
Rows: 0x277b50, 0x277b83, 0x277bde, 0x277c71, 0x277dda, 0x278450, 0x2786c0, 0x278990,
0x278be0, 0x278ee0, 0x7fb04f. Every other speaker tag is a full word (Sai, Akari, Hikaru,
Tsutsui, Mitani, Kaga, Kishimoto, Akira, Heihachi, Meijin, Kaneko); "M.Sis" is the only
abbreviation, on the Go-club screens a first-time player meets early.
Proposed: `Sister` — 6 bytes, exactly the JP tag width (三谷姉 = 6), and shorter than the
longest existing tag ("Kishimoto", 9). Rule 10 (+ rule 4 name forms).

### A15 (P3) — Coordinate separator: pipe vs hyphen (rule 10)
Lessons write coordinates with hyphens: `3-3 makes it easy to take a↓corner.` (0x2f0182),
`3-4 covers the corner…` (0x2f030c). The engine and the tutorial hint use pipes for the same
kind of pair:
- 0x672f8 and 0x67a5c `%dの%s` → `%d|%s` → propose `%d-%s` (same width)
- 0x2fc7a9 `7|3 5|6 2|8 suggested` → `7-3 5-6 2-8 suggested` (same width)

### A16 (P3) — Missing terminal period: 0x2dd5d8
JP `着手禁止点には例外もあります。` (31) — EN `Exceptions exist to this↓rule` (29) →
`Exceptions exist to this↓rule.` (30 ≤ 31 ✓). The JP has the 。 and the tutorial prose class
ends its sentences. (The textreview `punct` family does not catch this row — it only fires on
dialogue-length strings.) Rule 10.

### A17 (P3) — "Cannot play at kou": 0x6708c
JP `コウのため打てません` ("cannot play because of ko", 19) — EN `Cannot play at kou` (18)
reads as broken English. Proposals: in-place `Cannot play: kou` (15 ✓) or the fuller
`Cannot play due to kou` (22 — exceeds max_len 19; verify/relocate). This popup fires on every
ko attempt during play. Rule 8.

### A18 (P3) — "pts" vs "moku" on the scoring screen (rule 10)
untranslated.tsv 0x2dd26b/0x2dd278 (JP 黒の地２４目/白の地２１目, pointers 0x2dcb2c/0x2dcb40 —
adjacent pool slots to the counting quiz) ship `Black ２４ pts` / `White ２１ pts`, while the
counting quiz two slots over says `Black 25moku` / `White 16moku` (0x2dd22e/0x2dd23b) and 40+
dialogue rows say "moku". Same quantity, two unit words. Proposal: `Black ２４ moku` /
`White ２１ moku` (+1 byte each; the full-width digits stay as-is per the pass-92 in-place
template decision — verify the slot takes the extra byte). If the controller rules the class
differently, the rewrite is corpus-wide, not these two rows — "moku" is the v0.3 register and
the glossary 五目半 row follows v0.3.

### A19 (P3) — 地合表示 "Evaluated": 0x7fc713 (untranslated.tsv)
JP `地合表示` (10, pointer 0x161d0) → `Evaluated`. The 表示 class is "Show X" — 0x67030
アタリ表示 `Show Atari`, 0x67050 お薦め表示 `Show Best` — and the drawn label for this very
setting is TERRITORY (text-index `gfx.match.begterr`). "Evaluated" is neither. Proposal:
`Show Territory` (+4 bytes — relocation needed; and confirm the screen at 0x161d0 first, it is
not visited by any routed tour). Rule 10.

---

## B. Cohesion / voice (rule 12, fidelity)

### B1 (P3) — 0x31496a: frustration rendered as pity
JP `あかり「あ〜っ、もう、↓くやしーっ！` (25) — EN `Akari "Ahh, what a pity!` (24).
くやしーっ is "so frustrating!" (a missed capture), not pity. Proposal:
`Akari "Ugh, so annoying!` (24 = same length ✓). Akari's register stays.

### B2 (P3) — 0x3133be: ungrammatical, apology lost
JP `わりぃ、わりぃ、手加減なしだったなー。` (39) — EN `Well there wasn't handicap↓after all.` (35).
"わりぃ、わりぃ" is "sorry, sorry"; the line is an admission of going all out. Proposal:
`Sorry, I wasn't holding↓back.` (29 ≤ 39 ✓). Speaker untagged in JP and EN alike.

### B3 (P3) — 0x274430: 惜しかったな is "that was close", not "too bad"
JP `ヒカル「フッフッフッ。惜しかったな。でもどんどんうまくなってるぜ。` (max_len 55) — EN
`Hikaru "Heh heh. Too bad.↓But you are getting better.` (52 ≤ 55). 惜しかったな marks a narrow
miss; "Too bad" marks regret. Proposal: `Hikaru "Heh heh. Close one.↓But you're getting better.` (54 ≤ 55 ✓).

### B4 (P3) — 0x27d264: "do just well" ungrammatical
JP `もう、私がついていなくても大丈夫でしょう。` (38) — EN `You can do just well without↓me now.` (33).
Proposal: `You'll be fine without↓me now.` (30 ≤ 38 ✓). Rule 8 + 12.

### B5 (P3) — 0x2fee56: 負けないぞ is "I won't lose"
JP `あかり「あ、アタリにされちゃった。でも負けないぞ！` (49) — EN
`Akari "Ah I'm in atari. But↓it's not ended yet!` (41). Proposal:
`Akari "Ah I'm in atari. But↓I won't lose yet!` (45 ≤ 49 ✓). Rule 12.

---

## C. Glossary near-misses

### C1 (P2) — "Koyo" for 塔矢行洋: 0x2cd0cd
Glossary line 24: 塔矢 | Touya | "his father 塔矢行洋 is the Meijin". The patch itself ships
`Meijin Kouyou↓Touya's go...!` (0x31f287) — 行洋 is Kouyou. The character-intro row 0x2cd0cd
(JP 塔矢行洋, 9) ships `Koyo`, dropping the "u". Proposal: `Kouyou` (+2; the slot runs to the
next pointer 0x2cd838, 52 bytes of room ✓). Rule 3 + glossary line 24. Visible on the
character screen next to the very row that spells it right.

### C2 (P3) — "tiger mouth" vs "tiger's mouth": 0x2c4777 vs 0x2ff0d3
0x2ff0d3 ships `tiger's mouth.` (correct — English Go literature); 0x2c4777 ships
`This tiger mouth is↓key point.` Unify on `tiger's`. The article fix (A2) brings 0x2c4777 to
41 bytes (= max_len, exact); adding the 's (+2 → 43) needs relocation. There is no glossary row
for カケツギ — propose adding one (kake-tsugi → "tiger's mouth") so the class is pinned.
Rules 6 + 10.

---

## Already owned / checked, no action

- **W/B ↔ White/Black mixing** in tsumego prose: owned by `tools/textreview.py`'s `wb` family
  and the status.md queue (1,130 findings / 320 templates; result cards 34/35 converted, 36/37
  and the in-match chips intentionally kept; 4 stone-count notation rows queued). Not re-flagged.
- **Full-width digits** in `Black ２４ pts` (untranslated.tsv): deliberate — pass-92 note keeps
  the digit bytes in place. Only the unit word is flagged (A18).
- **Cyrillic button glyphs** В/Г/Д/Ё/Ж/ЗИ/ЙК: intentional — the JP font renders them as button
  icons. Only the one glyph *swap* (A1) and two missing spaces (A6) are defects.
- **"I'll nigiri." family** (0x2cbe63–0x2cbf23, 0x7fb17c, 0x7fb194): consistent v0.3 register,
  kept deliberately.
- **Dialogue "komi … moku" vs drawn "KOMI"**: v0.3 register; the glossary 五目半 row follows
  v0.3. A rule-6 tension worth a controller ruling, but no individual string is wrong.
- **0x672e0 digit map** 〇一二三四五六七八九十 → " 0 1 2 … 9 0": the 十→"0" entry has no
  provable harm (mapping table; 十 is not shown as a digit anywhere routed). Left alone.
- **EN-only added rows** (0x2d983e, 0x2d993e, 0x2cce71, JP column empty): deliberate additions,
  read fine in context.
- **Honorifics kept where present**: `Akari-chan` (15+ rows), `Inoue-san` (0x31c5c3, 0x31c7ca),
  `Meijin` tags — the policy works; only the drops (A8) are defects.

## Gate coverage today

- `tools/compliance.py` gates only the 7 JP-order name pairs (Shindou Hikaru, …) and the Avoid
  spellings (Toya, Shindoh, Tsitsui, Kaiou, Sa-i). **None of the findings above are in its scope.**
- `tools/textreview.py` gates: `wb`, `nameorder`, `stray` (double space / space-before-punct),
  `case` (ALL-CAPS class only), `sentence` (lowercase dialog start), `punct` (dialogue terminal
  punctuation), `token`, and `variants` limited to the komi/handicap/beginner families. Of this
  report, only 0x2fcffd (`that's the basic of yose.`) surfaces anywhere — via the `sentence`
  family, as a false positive (it is a continuation line, not dialog); the proposed fix keeps it
  lowercase. **Everything else listed here is gate-invisible today.**

## Suggested queue order (for status.md — not edited here)

1. One-line text fixes, zero width risk: A1, A3, A4, A5, A6, A7, A16 (+ B1–B5).
2. Relocation batch (pass-101 mechanism): A2 (14 rows), A17-full, A19.
3. Class passes: A8 honorific audit (104-row JP scope), A9, A10, A11, A12, A13, A14, A15, A18.
4. Glossary rows: 碁 → Go; カケツギ → tiger's mouth; C1 fix with A8's screen audit.
