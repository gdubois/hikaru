# Pass 199 (2026-12-17): nigiri family unified on the recognised term (decision 52)

- User ruling: where a domain has a recognised term, use it. Evidence: Sensei's Library
  "Nigiri" (keywords Go term / Rules), ja.wikipedia 囲碁用語, and the game's own definition
  row 0x2d9b9a ("Nigiri: guess whether the number of stones the opponent grabbed is odd
  or even..."). Rule 6 (settled domain vocabulary) applies; the family was split between
  9 verb-jargon rows ("I'll nigiri.") and 2 P5 rows ("take it").
- Applied: family unified on the nominalised term across all 11 verb rows - 0x2cbe63,
  0x2cbe7c, 0x2cbe93, 0x2cbeaa, 0x2cbec1, 0x2cbed8, 0x2cbf0c, 0x2cbf23, 0x2d9c37,
  0x7fb17c, 0x7fb194 - shipping "I'll do the nigiri." / "I will do the nigiri." /
  "Let me do the nigiri." forms; the P5 "take it" direction is reverted (decision 52
  supersedes it). Glossary row added citing the authority; rule 6 gains the nominalisation
  sentence (submodule 08d2fe9): a term the source uses as a verb may be nominalised when
  the term itself is a noun in the target literature.
- Dialog wrap: the splitter hard-wraps at 28 cells (dlgwrap CAPACITY, pass-177 pin) and four
  rows crossed it mid-word once lengthened (Heihachi 0x2cbf0c, Kishimoto 0x7fb17c,
  Meijin 0x7fb194, Hikaru 0x2d9c37); each gets a word-edge ↓ break ("I'll do the↓nigiri."),
  the corpus's own manual-break form. The other seven verb rows measure 27 cells and keep
  single-line. Noun rows were already on the term and are untouched.
- Gates: build sha1 696539ff4f6713fcdbea881d7bbd0293f9c23653; check 537 passed / 12 skipped.
  The carried-rulings pin that guarded P5's "take it" strings is re-pinned on the term form
  plus a family-consistency assert over the 11 verb offsets. No routed scene proves the
  dialog surface on-screen (known limits (d)); the build + check gates carry the width.
- Commits: e06a85f (tsv, glossary, decisions 52, open-bugs U5 close, status, test re-pin) -
  its subject reads "pass 198" while the pass-198 slot was already taken by the banner-ink
  landing; this entry is the pass-199 record of the same work. 9c1fac3 bumps the submodule
  pointer for the rule 6 sentence. NOT pushed: push is user-gated.
- Dead ends: none. The first check run after the batch failed the dlgwrap gate on the four
  long rows - the ↓ breaks are that gate's fix, not a workaround.