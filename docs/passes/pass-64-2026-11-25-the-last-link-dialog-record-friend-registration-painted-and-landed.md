## Pass 64 (2026-11-25): the last link-dialog record - friend registration - painted and landed

Main session (no subagent): `gfx.linkmsg.friend`, the one record of the `0x2CF250` table still
`dead` by judgement (pass 62), is now painted, so all 13 records carry English.

- Stage `patches/gfx_linkfriend.tsv` (103 rows, 2179 B over payload `0x3C5A44-0x3C66C4`), cell map
  `patches/gfx_linkfriend_cells.txt` (100 windows from a `tools/tilecells.py` sweep, 98 of them
  glyph tiles), last entry in `build.py`'s `GFX_STAGES`. Copy: `NOT REGISTERED AS A` (top 56, x 63)
  / `FRIEND. REGISTER?` (top 70, x 68) - the pass-62 proposal as one line is 161 px, 1 px wider than
  the record's credited band, hence the break after `A`; no abbreviation.
- The box gap in `docs/re/link-records.md` is closed: credited cells span cell rows 48-88, x 40-199,
  so the 2-line box is `(40,48)-(200,96)` - same as `setup`/`saved2`. And the credited cells equal
  the HG-01 placements exactly (tile 0 = plate on the other 90 cells), pass 63b's finding confirmed
  for a sixth record, so the committed map is provably complete.
- Forced without a cable: the box-script entry operand at `0x2CF59C` repointed
  `50f22c08` -> `80f22c08` (`work/gfx/p64/poke_n3.tsv`), then `tools/routes/multiplayer.txt` f7970.
  Roles base is the record's own JP frame, `docs/re/graphics/link_friend_forced.png`.
- Proof: `tools/gfx_inklines.py --en` on the **shipped** build with only the poke applied reads
  exactly the two lines (rows 57-63 x64-176 centre 120.0; rows 71-77 x68-168 centre 118.0) against JP
  ink (rows 56-68 x47-192, rows 70-86 x73-163) - centred on the kana, 4240 px changed, bbox
  x45-194 y54-89, all inside the box. JP|EN crop `docs/re/graphics/link_friend_pair.png`.
- Landing: `tests/test_gfx_linkmsg.py` covers the record (map + roles base + recipe must reproduce
  these bytes; now 12 records, 3 tests), `docs/text-index.tsv` row `gfx.linkmsg.friend`
  `dead` -> `painted` with the measured box and the reachability argument.
  `tools/hgmap.py` docstring fixed (`map_entries` returns 4-tuples, the docstring said 3).
- Integration proof that nothing else moved: unstaging this one stage from the new build reproduces
  the *previous verified build* byte-for-byte (`4aa36ef7…`), and the diff span is `0x3C5A64-0x3C6690`
  inside the record. So the battery cannot bleed - and the battery (19 screens) still reads SAME
  `boot` `archive` `title` `modes` `hub`, DIFF `name_entry` 2436, `name_warn` 2173, `options` 2457,
  `crt_record`/`record_*` 5392, `match_setup` 10230, `multiplayer` 10090, `freeplay` 2027,
  `match_tabs` 4013, `komi_values` 9338, `hcap_values` 9350, `beginner_page` 9962,
  `freeplay_panel` 710.
- Build `8d66e2152b16332b9580381c2c2d1b774aed32d6` (crc32 `8EC93109`), free ROM space `0x7fc78b`
  unchanged; `tools/check.py` 124 passed 1 skipped; smoke ok (`tools/smoke.py`, no flags - the
  AGENTS line was stale and read the flags as the ROM path, fixed);
  `dist/hikago_en_gfx_8d66e215.bps` 219722 B self-verified (base crc32 `5A6C7537` -> result
  `2F418890`). Not published.
- Not checked, and stated as such in the index and in `docs/re/link-records-64.md`: no real cable
  session has ever selected this record. GBA link lives in mGBA's Qt frontend
  (`MultiplayerClient`), not in the headless `libmgba` this harness drives, so two linked instances
  are out of reach; the friends-data confirm string (`text/untranslated.tsv:81`) shows the feature
  exists. A painted record nobody selects is a smaller risk than a Japanese one somebody does.
- New trap in `docs/skill-gotchas.md`: `textindex.py --found --notes "..."` in double quotes lets the
  shell command-substitute backticks and records the row with words silently deleted.
