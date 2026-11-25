## Purge 2026-11-25 upstream files and screenshots out of git

### What

`git filter-repo --invert-paths` over all refs dropped:

- `docs/re/hikago/` — upstream (ricbit/macmillan333) release material: `hikago.xml`, `menu.act`,
  their Java inserter (`Script/TextBlock/TextLine/ControlString/TextBlock/XMLHelper`), their
  `README.md`, and their 24 redrawn scene-label BMPs.
- `patches/hikago_v0.3_text.bps` and `patches/upstream/hikago-2017-07-18.zip` — the text base and
  upstream's 2017 release (`_hikago.ips`).
- `docs/re/graphics/` (22 link-dialog PNGs), `docs/re/refs/` (2 Japanese screens),
  `tools/plate_base.png` — screenshots of the game.
- `tools/fonts/DotGothic16-Regular.ttf` — the OFL font binary; the patch ships rendered glyphs, and
  anyone can re-download it from Google Fonts.

Every path stays on disk as a local input and is now gitignored. 130 commits -> 129 (one commit lost
its only content and dropped); all SHAs are new. `origin` was re-added after `filter-repo` removed it.

### Why

Copyright: the text patch, its xml/java source and their BMPs are not ours to redistribute, and
screenshots of a commercial ROM are derivative work. The repo was public, so the pre-rewrite history
stays reachable on GitHub by SHA until the remote is rewritten (next session: force-push, plus a
GitHub support request to drop cached views and dangling commits).

### How to repeat / undo

- Pre-rewrite state is bundled at `work/pre-purge.bundle` (gitignored; move it somewhere durable if it
  matters). Local copies of the dropped files: `work/purge-files/` and, after this pass, back in place.
- Sweep used to find candidates: `git rev-list --all | while read c; do git ls-tree -r -l --full-name
  "$c"; done`, then NUL-check the first 8 KiB of every blob. Gotcha: `git rev-list --all` includes
  fetched remote-tracking refs — after re-adding `origin` and fetching, sweep `refs/heads/main` or the
  old history shows up as still dirty.

### Verification

- Only text blobs remain: 515 unique blobs across the rewritten history, the only odd extension is
  `tools/mgba-shim.c`.
- `python3 -X utf8 build.py` on the untracked inputs reproduces the same playtest image
  (`4aa36ef79c1104a704cca16092e09680c5e12d9c`), so no ROM byte moved.
- Gates that read the purged files skip instead of crashing when a file is absent:
  `tests/test_text_patch.py` (the bps), `tests/test_gfx_link.py` (the reference shot),
  `tests/test_gfx_linkmsg.py` (the seven plate shots).
- Provenance kept where it belongs: `docs/re/upstream.md` lists every untracked input with its sha1
  and where to get it; `docs/re/text.md`, `docs/fonts.md` and `AGENTS.md` point there.

### Not checked

- Whether GitHub's UI/API still serves the old commits after the force-push (needs the push and, for
  a real purge of cached/dangling objects, a GitHub support request).
- Nothing was pushed.
