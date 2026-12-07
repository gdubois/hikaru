## Pass 98 (2026-12-07): the name row is one string through a record pointer, and the band edge clips at twelve chars

## Symptom and the wrong prior claim
Pass 96 §1 reported the kifu summary's name row ("白 ★ Akari" on the build vs "白 ★藤崎あかり" on
base) as a string/table defect: "the v0.3 western-order swap emptying the surname field the row
reads". `docs/status.md` and the v0.5 release notes repeated it. The two-field mechanism was never
measured - this pass measures it.

## Measurement (byte patches on a copy of the built ROM; no rebuild)
- The EN name sits **in place at the JP slot** `0x679f8` (`Akari\0` plus leftover JP bytes after the
  NUL). Each table slot is as tight as the JP string it replaces (12 bytes for 藤崎あかり), so a
  14-char name cannot live in place even if the string wanted to.
- The record at `0x67888` is `{u32 ptr, ...}` with ptr = `0x080679f8` (the JP slot); the table's
  records run at stride 20 from `0x67874` down to `0x678c4`.
- **Repoint proof**: write `Akari Fujisaki\0` into free space `0x7fc78b`, patch the record ptr to
  `0x087fc78b`, run `tools/routes/kifu_saved.txt` at f43500
  (`work/gfx/p98/scratch_gba_f043500.png`): the drawn name moves and renders the relocated string.
  The row follows the record pointer and draws one NUL-terminated string; there is no second field.
  (The first probe packed `0x0807fc78b`, a nine-nibble constant off by a nibble, and the row drew
  garbage - a pointer-arithmetic trap, not a mechanism result.)
- **Field width**: the row font runs ~11 px/char; the name starts x≈45 and hard-clips at the purple
  band edge x≈184 (`work/gfx/p98/row_zoom.png`): a ~12.6-char field. `Akari Fujisaki` renders as
  `Akari Fujisa` plus a cut glyph. `Hikaru Shindou` (14) and `Heihachi Shindou` (15) cannot fit
  either; only <=12-char full forms fit (`Akira Touya`, `Tetsuo Kaga`, `Yuuki Mitani`, glossary
  spellings) - and no routed screen draws those three entries.

## Verdict
Not a text defect. The v0.3 string is simply the single token, and the token mirrors how the source
calls the cast: side cast by surname (Kaga / Mitani / Tsutsui), leads by given name (Akari /
Hikaru / Akira / Heihachi). Showing full names needs a wider band or a smaller row font - an engine
slice, out of text scope: ruling 39 in `docs/decisions.md`, queued as improvement (8) in
`docs/status.md`. Pass 96 §1 corrected in place; `dist/notes-v0.5.md` corrected locally (the
published GitHub release notes carry the old sentence - re-issue at the next release).

No ROM byte changes: build sha1 `23a1f495aa128f457d56e2b03d60d7c6f93c06f5` unchanged, nothing
re-cut, no battery row to re-run.

## Registration
- Probes: `work/gfx/p98/` (scratch.gba, both repoint shots, `row_zoom.png`) - `work/` is gitignored.
- No tool promoted: the repoint probe is a nine-line byte patch, and its procedure is recorded here.