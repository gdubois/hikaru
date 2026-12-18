## Pass 207 (2026-12-17) - bulk compliance sweep: given-name dialogue fixes and wb976 waiver revoked

## The ask
User (2026-12-17): "retranslate all the lines and be careful to be consistent with all the rules
and with all the lines (whether originally translated in 0.3 or not)". This pass is the compliance
sweep over the EN corpora (script.tsv dialogue + the untranslated/compliance UI rows): the
person-reference violations it found are fixed, the one stale waiver is retired, and a machine lint
per corpus keeps the rule set enforced after the sweep.

## Dialogue fixes (text/script.tsv) - bare family names -> given names
Rules 19/20/21 (person reference) bar a bare lead family name in dialogue and "this/that
person|guy" demonstratives; rule 7 drops the honorific, so the JP surname+honorific address
(筒井さん / 三谷くん / 塔矢くん) has no EN form that keeps the surname. The EN reference moves to
the glossary-confirmed given name (glossary.md: 筒井公宏 = Tsutsui Kimihiro, 三谷祐輝 = Mitani
Yuuki, 塔矢アキラ = Touya Akira) - the natural EN reference for a classmate/friend:
- `0x314d34`: "Tsutsui taught me ..." -> "Kimihiro taught me ..."
- `0x7ff5d2`: "it's Mitani in class 3." -> "it's Yuuki in class 3."
- `0x7ff626`: "Aren't you Touya?" -> "Aren't you Akira?"
Pinned by `tests/test_bulk_compliance_dialogue.py::test_pinned_rule19_given_name_fixes` (the three
given-name rows present; the stale strings absent).

## UI waiver revoked (text/waivers.tsv) - wb:976
The `wb 976` record-capacity waiver (a standalone W/B player-color token overflowing its slot) is
stale: script.tsv line 976 now ships the full capitalised colour word "White", so no W/B token
remains to waive. Removed; pinned by
`tests/test_bulk_compliance_ui.py::test_wb_976_waiver_revoked` and `test_no_stale_waivers` (every
remaining waiver still triggers a live finding on script.tsv).

## Lints (new, one per corpus)
- `tests/test_bulk_compliance_dialogue.py` - scans the EN column of `text/script.tsv` for rule 7
  (honorifics), 8 (unlisted non-ASCII / full-width punctuation), 9 (ALL-CAPS bodies), 19/20/21
  (bare lead family names via LEAD_FAMILY + the pinned stale strings; "this/that person|guy"
  demonstratives); pins the three given-name rows.
- `tests/test_bulk_compliance_ui.py` - scans `text/untranslated.tsv` + `text/compliance.tsv` for
  rule 11 (full-width punctuation, kana), 22 (player-color capitalisation), 2 / decisions.md 33
  (Western given-name-first order), 10 (Title Case menus/labels vs sentence-case status messages,
  pinned by offset); pins the given-name order, the full given-first character names, the moku-row
  colour words, and the wb:976 revocation.

## Verification
`tools/check.py` green on build `0b8c7be5`: the two lints, the stage/stage-row gates
(`caret_u5_hook` last in FROZEN_ORDER) and the full suite.