## Pass 83 (2026-11-29): The release chain re-cuts the addendum on its real base

Coordinator pass: verification and packaging of passes 80-82, no stage bytes changed.

- Rebuild at `5348d6f` reproduced `build/Hikaru no Go (English).gba` sha1
  `81812180016a38ab8eebeb133ba489b90cf5880b` **byte-identically** - so passes 81's tab/pad/plate
  commits moved no stage bytes, they were measurement-only. After pass 82's revert-and-re-serve the
  same sha1 came back again, which also proves HEAD's stages reproduce exactly that image.
- `tools/smoke.py --smoke` on it: `smoke ok: final frame has content`. Battery: 19 screens,
  JP|EN pairs, `tools/qa_kana.tsv` counts match (19 shots pinned) - no re-pin needed, the pass-80
  note about a stale 2504 px pin was about a JP|EN diff count, and this repo has no
  `tools/qa_baseline.tsv` (that pin lives only in game 2).
- `tools/check.py` green after pass 82 (`230 passed, 1 skipped` at its commit, hook-run).
- **Addendum re-cut**: `dist/hikago_en_gfx_addendum.bps` **69,444 B**, base
  `work/qa/addendum/v03.gba` (sha1 `6fa52f27afcdaa9b8427d20be0a0661ce8fec931`, crc32 `8EC93109`)
  -> result crc32 `4C011C16`, self-verified. Release notes drafted at `dist/notes-v0.4.2.md`.
  Nothing published - the user says so.
- **Trap paid, recorded in `docs/status.md`:** cutting that same filename against the **bare JP
  dump** yields a 219,553 B full-shape patch that is also self-verified and plausible, and breaks
  the published contract (the README tells players to apply upstream's v0.3 text first). The
  `bps.py make` base argument *is* the release contract; check the byte count (~69 KB) before
  trusting the file.
- Both patched images handed to the user for playtest with their sha1s (game 1
  `81812180016a38ab8eebeb133ba489b90cf5880b`, game 2 `697c8d7da0ce6cda3929c920b562221784dd2a36`).
