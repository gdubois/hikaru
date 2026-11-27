## Pass 68 (2026-11-27): name entry, the mode machine is mapped, no data-only boot on A-Z exists

### Scope
Ruling 36 (boot the keypad on the A-Z grid, kana unreachable) - can game 1's name entry get
that without new engine code? Probing only; nothing shipped. Playtest routes and dumps in
`work/qa/p68/`; the state model and the dead ends are now `docs/re/name-entry.md`.

### What the engine actually does
- Scene block `0x0200CFC8` is memset (0x2D4 bytes) by `0x08021F90` through the filler at
  `0x0800744C` on every entry (f4569 of `work/qa/p68/r_typed2.txt`); pokes before that are
  erased, pokes after persist.
- Mode state is the u16 pair `0x0200D1D6/D1D8`: kana `(1,0)`, alphanumeric `(1,2)`. The
  display art-object slots are `0x020051DC` (chain head, fixed) and `0x02005234` (panel
  record, kana `0x082CE980` / A-Z `0x082CE9A0`).
- Everything is driven by a script interpreter (handler table `0x08022074`, op byte =
  `[handler+3] - 0x11`): the name-entry boot stream `0x082CEAB0` loads the plate and reaches
  `F7040003`, a 3-way branch to the mode bodies at `0x082CEACC/AE4/AFC`; each body is
  `40000000 <art record>, F8010004 <mode>, F5000000 <back>`. `40000000` sets the art slot;
  `F8010004` sets the mode pair.

### What was tried and what holds
- Art edits are safe: `0x2CE980/984` (and `990/994`) -> `0x08340D44/0x083E9044` boots the
  A-Z grid (p5/p24), but typing stays kana - the composer glyph table is set by the
  key-press handler (the `FC010003` arming path), not by the mode fields or the art record.
- Changing body0's store word (`0x2CEAD8`) to any nonzero value hangs the interpreter in the
  `0x0744C` fill loop (black screen; proven with art left kana, art consistent, value 1 and
  value 2 - the failure is the store itself, not the pairing).
- Swapping the `F704` table slots boots the alnum body but leaves the mode kana (typing kana),
  and then any mode-button press hard-crashes (scratch2).
- RAM pokes of the mode pair - before init, after init, pinned every 20 frames - never move
  the composer to latin (pokeB: D1D8 pinned 2 during typing still inserts kana).
- A cave hook after the init memset (free `0x087FC790`, gated on the scene config pointer)
  hung boot too - an early store into the block corrupts the previous scene.

### Consequence
Ruling 36 stays open for game 1: shipping the keypad as-is (JP modes, A-Z button already
labelled in English) is the current plan; the patch target is the composer default the
`FC010003` key handler installs, which needs the handler itself traced (next slice, leads
in `docs/re/name-entry.md` §Consequence). `p21`'s rewired kana-button handler
(`0x2CEB24/28` -> body2) survives presses and never flips the panel - the kana half of the
ruling is reachable by data alone once the boot half lands.

### Also in this pass (ruling 33 compliance, started before the probe work)
`text/script.tsv` / `text/untranslated.tsv`: Western name order in shipped-shaped strings
(`Touya Akira` -> `Akira Touya`) and the roster/name-column cells re-lettered to given names
(`Shindou H` -> `Hikaru` etc.) where the cell width made the JP-order initialism useless.
The compliance sweep continues; these rows are the Akira intro, match-record rosters, and
the match-player label rows.

### Gate
`tools/check.py` green. New tool: `tools/nameentry_probe.py` (stores / chain); routes
`tools/routes/p68_*.txt` kept as probes.
