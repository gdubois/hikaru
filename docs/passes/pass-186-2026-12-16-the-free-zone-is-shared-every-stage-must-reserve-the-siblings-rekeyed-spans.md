## Pass 186 (2026-12-16): the free zone is shared: every stage must reserve the siblings' rekeyed spans

The build ran `tools/text2.py insert` three times over the same ROM (untranslated,
script, compliance). Each stage chained its overflow strings past the rekeyed
(RELOC_FLOOR) spans of its OWN rows only. The audit sim reserves every TSV's spans
("insert()'s reserved list is all rows") - the code had drifted from its own comment.
Consequence on the shipped tree: the untranslated stage's chain placed strings at
0x7FC78A and 0x7FC7B5, inside the script stage's in-place RELOC spans; the script
stage's writes then sliced them mid-string - the audit reported pointer 0x2D5058 not
landing on its string, and a stage dump read `Sa Black` at 0x7FC78A (`Sa` tail of the
chained `Save data is damaged...` + the script row's ` Black` at 0x7FC78C).

Fix: `insert(built, tsv, out, pool=0, reserve_tsvs=())` adds the sibling TSVs' RELOC
spans to the chain's skip set; the CLI grew `--reserve=a.tsv,b.tsv` and build.py now
passes the other two TSVs to each of the three insert stages. Rebuild: audit findings
4 -> 0, stage-1 frontier 0x7FFD52 == the audit sim's placement.

Regression: `tests/test_text2_reserve.py` - synthetic two-stage ROM, chained string
must skip the sibling's span; the negative control replays the pre-fix call shape and
asserts the cut reproduces, so the test dies if the reservation is dropped.

Same fold, same gate run:
- max-column repair: `tools/fix_tsv_max.py` repaired under-declared `max` columns in
  `text/script.tsv` / `text/untranslated.tsv`; `tests/test_scriptmap.py` pins every
  row's en bytes against its pointer slots (in place or repointed) on the built ROM.
- P5 (code review): the にぎる pair rows 0x7FB17C / 0x7FB194 landed on the ruling
  rung (`I'll take it.` / `Let me take it.`).
- Button false positives waived: `text/waivers.tsv` +3 rows (116/402/2408 - `B` is the
  GBA button in the review-mode key list, not the color Black); textreview --check
  back to 0 binding unwaived.
- pass-184 entry heading slugged so `tools/splitstatus.py --check` passes.

Gates on build sha1 `803572135a5d73c9df2b60219c1a1d8fa68baf90`: check green
(508 passed / 10 skipped), audit 0 findings, smoke green (WSL), battery 21 screens
kana-match with the dialog surfaces re-read on vision (freeplay panel, kifu saved).
The にぎる pair itself has no routed screen (no key route reaches a dialogue scene,
known limit d); its proof is the audit chain: pointer 0x2CC978/0x2CC9A8 land on the
ruling bytes in the built ROM.