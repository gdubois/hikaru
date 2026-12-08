## Pass 103 (2026-12-07): the tone review lands and the opponent select keeps its honorifics

**Date:** 2026-12-07 · **Scope:** `text/script.tsv` (83 rows), `text/untranslated.tsv` (2 rows).
Source: `docs/re/tone-review.md` (25 finding groups). Binding rules checked per row:
`tools/shared/TRANSLATION-RULES.md` (14-rule FINAL set), `glossary.md`, decisions 32/33/34.

Fit method is measured the way the build measures it: `len(EN.encode("cp932")) + 1` vs
`max_len`. A row over the slot was relocated through the pass-101 mechanism (string moved to
the free area, pointer row repointed, `patches/rel.tsv` row written by `build.py`); nothing was
rephrased to dodge a slot except where noted. 60 of 83 script rows + both untranslated rows
relocated; the built scratch ROM was verified end-to-end: **every overflow row's pointer in
`work/gfx/p103/scratch.gba` resolves to free-area bytes equal to the new EN (65/65, incl. 3
pre-existing relocations).**

### A1 (P1) — wrong button taught, 0x2faeb9 — in place
`Use Ж when you want an↓accurate report.` → `Use Ё when you want an↓accurate report.`
JP says Ё (territory analyzer); Ж is the hint button (siblings 0x2faa5d/0x2faacf pin the
mapping). Same byte length, fits (41 ≤ 42). Rules 8 + 3. No route reaches the tutorial screen;
proof is the in-place build.

### A2 (P2) — missing article, 13 rows — relocated
0x2b6157 0x2b6457 0x2b7107 0x2b73f7 0x2b76e7 0x2b92e7 0x2bb4f7 0x2bf527 0x2c2d37 0x2c3007
0x2c3567 0x2c4237 0x2c49e7: `Correct. It's key point.` → `Correct. It's a key point.`
+2 bytes over the 25-byte slot → relocated (the review's "verify the popup wrap" caveat: the
sibling two-line rows already ship the article form, and the slot is not a read cap, but the
contract's fit rule is cp932 bytes + NUL vs max_len, which says relocate). Rules 8 + 10.

### A3 (P2) — typo/grammar cluster, 11 rows
| Offset | old → new | fit |
|---|---|---|
| 0x2b8d4a | `B can play her and kill W.` → `B can play here to kill W.` | in place |
| 0x2d7fc0 | `surrouding` → `surrounding` | relocated |
| 0x2e511f | `accidentaly` → `accidentally` | relocated |
| 0x2e6299 | `white stone.` → `white stones.` | relocated |
| 0x2ee1cb | `instead of defends.` → `instead of defending.` (+ `white`→`White`) | relocated |
| 0x2fac13 | `occations` → `occasions` | in place |
| 0x2f5290 | `persuit` → `pursuit` | in place |
| 0x2fcbdf | `aggresive` → `aggressive` | relocated |
| 0x2fcffd | `basic of yose` → `basis of yose` | in place |
| 0x2fc756 | `LosingBy` → `Losing By` | relocated |
| 0x7fb9bf | `transfered` → `transferred` | relocated |

Rule 8. The review's width notes said "all fit"; the build's cp932 byte count says otherwise for
six rows — relocated instead of rephrased (contract prefers the proven relocation over a rephrase).
0x2ee1cb's `White` capitalization rides with the queued W/B pass, per the review's note.

### A4/A5 (P2) — garbled tsumego explanations — relocated
0x2ecea6: `Black instead of escapes,↓plays here.` → `Black must not escape.↓Black plays here.`
0x2ecfd6: `Actually, no. Let's think↓about why not.` → `White's 3 stones can't↓escape. Let's think why.`
(rule-compliant variant: avoids the bare `3W` token per the review, keeping the W/B pass clean.)

### A6 (P2) — "PressЁ"/"PressЖ" spacing, 0x2fc734 / 0x2fc785 — relocated
`PressЁ` → `Press Ё`, `PressЖ` → `Press Ж` (sibling ships `Press Ё.` with the space). The two
prompts now match their JP glyphs (Ё = analyzer, Ж = hint). Over the 8-byte slot → relocated.

### A7 (P2) — 0x67a10 `Evaluating` → `Analyzing` — in place
Same JP as the shipped "Analyzing" class; rule 10. 9 ≤ 11.

### A8 (P2) — dropped honorifics on opponent select, 12 rows — relocated
0x2ccf1e `Hikaru?`→`Hikaru-kun?`, 0x2ccf2b→`Akari-chan?`, 0x2ccf3c→`Tsutsui-kun?`,
0x2ccf47→`Mitani-kun?`, 0x2ccf52→`Kaga-kun?`, 0x2ccf5d→`Akira-kun?`, 0x2ccf6a→`Kishimoto-kun?`,
0x2ccf75→`Heihachi-san?`, 0x2ccf82→`Kaneko-san?`, 0x2ccf8f→`Meijin Touya?` (title, no honorific
needed), plus dialogue 0x27289e `Mitani`→`Mitani-kun in class 3` and 0x272c30 `Touya?`→`Touya-kun?`.
Glossary ruling: honorifics kept. All over their 6-11 byte slots → relocated.
**Shot proof:** `work/gfx/p103/shots/a8dlg/scratch_gba_f009700.png` and `_f010000.png` (match_setup
route, f9400 card) show the dialog rendering `Akari-chan?` with the honorific, no clipping;
`shots/a8/scratch_gba_f009400.png` shows the card screen itself.

### A9 (P3) — moku spacing, 5 rows — relocated
0x2d7f87/0x2d7f8e/0x2d7f95 → `15 moku`/`16 moku`/`20 moku`; 0x2dd22e `Black 25 moku`,
0x2dd23b `White 16 moku`. One spacing class across the answer list and scoring screen.

### A10 (P3) — "ji" jargon vs "territory", 4 rows
0x2d61d0 (in place), 0x2d62b8, 0x2d640f, 0x2d6566 (relocated) — all now teach `territory`.

### A11 (P3) — 0x2d981b teban → turn — relocated
`The order is called↓a turn.` — the next line teaches "turn" anyway.

### A12 (P3) — lowercase "go" → "Go", 7 rows
0x2757cd, 0x277c71, 0x27ac5b, 0x2ee319, 0x301d30, 0x3130fb, 0x7fb04f. Glossary row 碁 → Go.

### A13 (P3) — missing periods, 3 rows
0x68444 `Tsum`→`Tsum.` (in place), 0x67350 `%s+Res`→`%s+Res.` (relocated), 0x67a6c `Res`→`Res.`
(relocated). **Shot proof:** `work/gfx/p103/shots/c1/scratch_gba_f008500.png` (crt_record route)
shows the record panel rendering `Tsum.` and `Comp.` together, no clipping.

### A14 (P3) — speaker tag M.Sis → Sister, 11 rows
0x277b50 0x277b83 0x277bde 0x277c71 0x277dda 0x278450 0x2786c0 0x278990 0x278be0 0x278ee0 0x7fb04f.
The only abbreviated tag in the game (rule 17 / one dictionary). The shorter `Sister` tag fits
some old slots in place, the rest relocated where the new string still overran them.

### A15 (P3) — pipe coordinates → hyphens, 3 rows — in place
0x672f8, 0x67a5c `%d|%s`→`%d-%s`; 0x2fc7a9 `7|3 5|6 2|8`→`7-3 5-6 2-8` (lessons' class).

### A16 (P3) — 0x2dd5d8 missing period — relocated
`Exceptions exist to this↓rule.`

### A17 (P3) — 0x6708c — in place
`Cannot play at kou` → `Cannot play: kou`.

### A18 (P3) — 0x2dd26b/0x2dd278 (untranslated.tsv) — relocated
`Black ２４ pts`/`White ２１ pts` → `…moku` (patch-wide unit).

### A19 (P3) — 0x7fc713 — relocated
地合表示 `Evaluated` → `Show Territory` (the 表示 = "Show X" class).

### B1–B5 (P3) — voice/fidelity rewrites
0x274430 `Too bad.↓But you are getting better.` → `Close one.↓But you're getting better.` (relocated);
0x3133be `Well there wasn't handicap↓after all.` → `Sorry, I wasn't holding↓back.` (in place);
0x31496a `Ahh, what a pity!` → `Ugh, so annoying!` (in place; くやしーっ is frustration, not pity);
0x27d264 (B4) `You can do just well without↓me now.` → `You'll be fine without↓me now.` (in place);
0x2fee56 (B5) `But↓it's not ended yet!` → `But↓I won't lose yet!` (in place; 負けないぞ).
Rule 12 (one register per character).

### C1 (P2) — 0x2cd0cd — in place
`Koyo` → `Kouyou` (glossary line 24 + the patch's own 0x31f287). 6 ≤ 9. The record-screen shot
above is the screen that lists these names (page 1 of 2); the row itself is in place and built.

### C2 (P3) — 0x2c4777 — relocated
`Correct. This tiger mouth is↓key point.` → `Correct. This tiger's mouth is↓a key point.`
Unifies on the shipping `tiger's mouth.` class (0x2ff0d3). 44 bytes vs 41 slot → relocated.

---

**Verification:** `build.py --scratch work/gfx/p103/scratch.gba` clean; pointer sweep of the
scratch ROM: 65/65 overflow rows resolve to the exact new EN bytes; shots above. `tools/check.py`
run after the entry landed; remaining failures are the stale `build/` ROM (needs the coordinator's
rebuild) and the status.md Pass-log line (coordinator's file), per the repo ruling.