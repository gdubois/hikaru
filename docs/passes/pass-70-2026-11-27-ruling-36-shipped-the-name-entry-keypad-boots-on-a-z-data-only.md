## Pass 70 (2026-11-27): ruling 36 shipped - the name-entry keypad boots on A-Z, data-only

### Scope
The ruling-36 engine slice queued by pass 68: find what actually selects the
composer glyph table and make name entry boot Latin with kana unreachable
(decisions.md 36). Traced by subagent `NameEntryTrace` on scratch ROMs
(`work/qa/p69/`), integrated by the coordinator.

### The mechanism (the pass-68 model was wrong twice)
- The keypad is a global EWRAM object at `0x0200B144`, not the scene block:
  byte `+0xC` mode (0 hira / 1 kata / 2 alnum), cursor col/row `+0xD/+0xE`,
  typed name = 4 **big-endian** SJIS pairs at `+0x10`. The composer char is one
  function: `0x081AD4C` = `BE16(table[mode] + 2*(row*15+col))`, `table` = three
  row pointers at **`0x08145190`** -> hiragana `0x080682C4`, katakana
  `0x080681F0`, alnum `0x0806811C`. BE pairs are why pass 68's byte-order scan
  "found no keypad table" (`0x8260` renders `A`).
- Pass 68's mode fields `0x0200D1D6/D1D8` are a **per-frame mirror**: the object
  re-pushes them into the scene block + 0x208 every frame (`0x081AD02-0x081AD1E`
  -> `bl 0x08022CB8`) - poking them is futile by construction. And
  `F8010004 v` is *wait until mirrored field == v*, not a store: body0 with
  `v=2` was an unsatisfiable wait, not an interpreter hang. The script never
  writes the mode; the object sets it from the cursor cell code (`0x081ABE4`:
  `0x52`->0, `0x54`->1, else 2).

### The patch (`patches/nameentry_az.tsv`, 4 words)
`0x145190` `c4820608`->`1c810608` and `0x145194` `f0810608`->`1c810608`: row
table slots 0/1 -> the alnum row (slot 2 already was). `0x2CEAD0`
`80e92c08`->`a0e92c08` and `0x2CEAE8` `90e92c08`->`a0e92c08`: the kana bodies'
`40000000` art operands -> the A-Z record `0x082CE9A0`. Post-patch literal
scan: the kana rows and kana grid records have 0 references - kana is
unreachable typing-side AND art-side. Wired as the last entry of build.py's
stage tuple (old-byte drift assert guards it).
`tools/gfx_labelpaint.py` FACES drops the two kana faces; regenerated
`patches/gfx_namebuttons.tsv` (50 runs / 215 B, from the unstaged image as
always): the 平仮名/片仮名 faces blank, A-Z/0-9 + OK stay.

### Proof (cold runs on the EN build `6adfc44b`)
- `name_entry.txt` f4600/f5300/f6300: A-Z grid at boot, kana keys blank plates,
  `A-Z / 0-9` + `OK` lettered (work/gfx/p70/name_az_pair.png).
- Typing (worker route `work/qa/p69/r_type2.txt` on the EN build, f5300):
  `0x0200B154` = `82 60 82 60 81 40 81 40` = `ＡＡ  ` at mode 0; the JP base
  inserts `82 a0` kana at the same presses (`work/qa/p69/p{1,2}_name5300.bin`).
- Worker scratch proof: kana-button press on the patched ROM keeps A-Z art and
  latin (`work/qa/p69/p2kana2/`), 決定 completes the scene with a latin name
  into the shop dialog (`p2btn/p2_gba_f008465.png`), and `name_warn.txt` also
  boots A-Z (`p2_name_warn/`).
- Battery re-run on `6adfc44b`: `name_entry` 2436->10516, `name_warn` 2173->10010 (keypad art + blank
  keys, by design), `crt_record`/`record_games`/`record_details` 5392->5638, `multiplayer` 10090->10336,
  `freeplay_panel` 710->754 - all the save-name remap below; every other row byte-equal to `68182f5f`.

### Integration finding (the one consumer the trace missed)
The row TABLE `0x08145190` is shared with the player-name display: an old save with a kana name
now renders the grid-aligned latin letters of those code positions (save `ああ` -> `ＡＡ`,
`work/qa/p70/header_zoom2.png` JP|oldEN|newEN). Ruled acceptable (ruling 36 rips kana out, RENAME
fixes a save) - recorded in `docs/re/name-entry.md` so it never re-opens as a gfx bug.

### Gate
`build.py` green (stage tuple +1), `tools/audit.py` 0 findings,
`tools/textindex.py --check` green (`gfx.name.keypad` row rewritten to carry the new stage/ranges,
status `painted`), `tools/compliance.py` 0, `jp_left` 0, smoke ok,
`tests/test_gfx_namebuttons.py` green on the blanked stage, `check.py` green.
Docs: `docs/re/name-entry.md` rewritten (mechanism + corrected pass-68 claims + the name-display
consumer), decisions.md 36 marked SHIPPED, two gotchas appended (`docs/skill-gotchas.md`).
