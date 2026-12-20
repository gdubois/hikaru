## Pass 229 (2026-12-20): record-header label "N" -> "Name " shipped; class-A name clip unchanged (known limit)

Slice: coordinator continuation (user: "continue the works and fix the remaining bugs";
"commit, push, release patch (3rd digit) then try RE"). One thing landed this pass:

1. **The record-header name-field label fix** (the "remaining bug" left half-done).
   `text/script.tsv` row 0x68418 (JP "名前 ") shipped the EN as the single glyph "N" - an
   unreadable placeholder the v0.3 text pass never finished. Fixed to "Name " (trailing space
   mirrors the JP structure and keeps the word off the name value). One-line diff; build.py picks
   it up through text2.py insert. No stage TSV, no cave, no hook - the label is a plain script
   string.

The release was NOT made. The class-A name-field clip (the bug the user pointed at) is still
open, and a label-only improvement must not ship as a "fixed" release. v0.7.13 is held - no tag,
no gh release - until class A is actually fixed. (The release.py gate chain ran green locally,
producing only gitignored dist/ artifacts.)

## Verification (the hard gate: emulator route + LLM vision read, not VRAM)
- `tools/mgba_run.py "build/Hikaru no Go (English).gba" --route tools/routes/record_panel.txt`
  (rec8 8-char-name save, frame 8000); vision read of the shot: header renders **"Name AA
  /Rank"** + star, Total row **"1W 0L 0D"**, **"Tsum. 0 / Comp. 3%"** - the label is legible (was
  "N ... /Rank").
- Project check green with the change in place (648 passed / 22 skipped).
- Release gate chain green: check -> smoke -> bps make -> re-apply compare -> notes sha1 gate.

## Class A status (unchanged, still a known limit)
The name field still clips to 2 glyphs for the 8-char save ("AA"). That is the class-A record
header known limit (pass-227 disposition): the label+name segment width is an engine-side row
extent, not a script string, so the label fix improves legibility but does not touch the clip.
Levers falsified passes 221-228. The scene-side fix (recovering the dropped name bytes / the
segment extent) remains the follow-up RE target - not started this pass.

## Tree state
Committed: script.tsv label fix + this entry + status/open-bugs. `dist/notes-v0.7.13.md` and the
local bps from the gate-chain run are gitignored, unpublished artifacts. No tag, no gh release.
No emulator state touched beyond the read-only route shot.
