## Pass 124 (2026-12-10): speaker names yellow from the dialog bank, the classroom white is a residual

The user re-reported the dialogue speaker names not-yellow from the tutorial classroom
(`build/sai_blue.ss0`, `build/hikaru_white_3.ss0`) and `tools/screencheck.py`'s
`speaker_yellow` failed on the routed salon. Pass 116 had repainted the wrong layer:
the box *frame*, not the *glyphs*.

Measurement chain (all probes kept or reproducible from this entry):

- The user's savestates are PNGs with a zlib `gbAs` chunk holding the core state; the
  1KB palette RAM sits at blob offset 0x0800. New `tools/sspal.py` extracts palette +
  the embedded screenshot without an emulator. The classroom state's live 16-word
  dialog bank is byte-identical to the raw table at `0x0FFD84` - the classroom is NOT
  code-assembled after all, it loads the same raw table the salon does.
- Sentinel pokes at `tools/routes/match_setup.txt` f8100 attribute the live words:
  dialog-bank entry 9 (cyan `0x7FEC`) = name body, entry 8 (teal `0x6308`) = the
  in-glyph stripe, entry 3 (white `0x7FFF`) = body text. Pass 116's rows repaint
  bank-0 frame entries 3/7 - a different layer, which is why the gate kept failing.
- Repaint in `patches/gfx_dlgnames.tsv`: all four dialog-bank copies
  (`0x067558/0x067578/0x067598/0x0FFD84`, offsets 423272…1047958) entry 9 -> `0x03FF`
  and entry 8 -> `0x0210`; entry 3 (body white) untouched. Old bytes verified against
  the base JP ROM (`tests/test_gfx_dlgnames.py`), new bytes proven on a scratch ROM.
- Proof: `tools/screencheck.py scratch --check speaker_yellow` PASS (161 yellow px);
  cold shot f8100 read with vision: "Ishikawa" yellow with dark-yellow stripe,
  "Welcome." white. The send-off scene shares the same four tables, so it follows.

Residual, documented not fixed: the classroom SPEAKER name is white and shares dialog-
bank entry 3 with the body text (byte-identical `(255,255,255)` in both the defect
shots; the salon poke proves entry 3 is the body). A table-level repaint of entry 3
would yellow every body line, so the classroom speaker stays white; fixing it needs the
renderer's per-span colour index (scene script / code), not a palette table. Cold-route
proof of the classroom was attempted and failed: the seeded save
`work/qa/tsg/w9p.sav` now resumes mid-story (splashes, then hub) and the
`lesson_panel` A-march ends before hub arrival, so no cold shot of the conversation
exists; the classroom row is state-measured.

Also: `tools/screencheck.py` docstring updated (the predicate now passes);
`docs/text-index.tsv` row `gfx.dlgname.palette` extended with the eight new offsets;
`docs/re/graphics.md` gained the "Speaker-name accent" section with the per-scene map.
Note: an accidental `build.py --help` run (no help handler) wrote `build/` mid-pass;
the build was restored byte-exact to the pre-pass sha1 `fea1d817…` from a scratch copy.