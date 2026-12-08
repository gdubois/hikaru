## Pass 114 (2026-12-08): yellow speaker names fit in two percent and the resign-dialog family was broken

The user asked to try coloring dialogue speaker names yellow and "see where that would get
us", with relocation allowed. Answer, in two numbers:

- **The engine consumes color tokens natively.** The base JP ROM carries 16 open..close
  token spans in its own text (`87 55 … 87 54` = red, `87 56 … 87 54` = yellow), e.g.
  `ⅡコミⅠ` (komi), `ⅢそのままⅠ`, and the resign/end-game confirmations, where the tokens
  wrap the choice-marker glyphs `84 43`/`84 44` (red yes / yellow no), not the words.
  Upstream's `@RED@`/`@YELLOW@` xml tokens are the same bytes. So a dialog box renderer
  consumes them by engine design; no printer work needed.
- **The budget is the wall.** 912 speaker lines (`Name "` prefix) in script.tsv; with the
  +4 B token pair only **8 fit in place**, and the trailing free pool is ~715 B, so at most
  ~12 more relocate => ~20 lines, 2% of dialogue. `docs/re/free-regions.md` has no bigger
  clean region (652 B code cave; 1.9 K runner-up needs a VRAM sweep). Yellow speaker names
  can only ever be an accent, never a system; decision with the user pending.

Trial mechanics proven on a scratch build: cp932 round-trips the token chars (Ⅱ U+2161 =
`87 55`, Ⅲ U+2162 = `87 56`, Ⅰ U+2160 = `87 54`, markers Г/Д = `84 43`/`84 44`), so the
TSV carries them as literal chars and `insert` writes the bytes. 20 lines colored, build
verified at the byte level, shot attempts failed only because no key route reaches a
dialogue scene (classroom first-sighting is unrouted); trial then reverted, build restored
to the v0.7.4 sha1 before the defect fix below.

## The defect the trial found (fixed here)

The token survey walked the system-message pointer table at `0x143140..0x143180` and found
four broken rows, all shipped broken in v0.7.x:

| offset | was | now |
|---|---|---|
| `0x67104` | `max 12` (slot is 44), en `Resign?` - the yes/no choices dropped | `max 44`, `Resign? / ⅡГYes / ⅢДNo` |
| `0x67130` | `max 21` (slot 52), empty jp, en relocated with bare Г/Д, no color | `max 52`, `End game? / ⅡГYes / ⅢДNo` |
| `0x670e4` | live, untranslated (ＣＰＵ思考中です) | row added, `CPU thinking`, slot 20 |
| `0x67070` | live, untranslated (地合表示) | row added, `Territory`, slot 12 (decision 22's noun) |

All four verified byte-exact in the build; free pool unchanged (no relocation).

## Tool bug the trial exposed (fixed here)

Three tools measured text in `shift_jis`, but `text2.insert` writes `cp932` and the token
chars (Ⅱ/Ⅲ/Ⅰ) exist only in cp932: `tools/scriptmap.py` decode, `tools/tbl_validate.py`
encode chain, `tests/test_scriptmap.py` expectation, and `tools/textreview.py` `blen`
(would have mis-measured Ⅱ as 3 utf-8 bytes instead of 2). All switched to cp932-first.
Gate: 345 passed / 6 skipped, smoke ok. Build sha1 `38337a39…`.
