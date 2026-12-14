# Reverse-engineering notes

One file per subsystem (text engine, pointers, compression, font, graphics). Mark every finding with how far it is
proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

Commands in these writeups cite the old pass-prefixed tool names (`p6_gfx`, `p12_tiles`,
`p16_io`, `p24_box`, …). `tools/README.md` maps every one to its current name - check the
name exists before running a copied command.

| File | Covers |
|---|---|
| chrome.md | Room-hub + record-screen chrome: the three still-Japanese labels (pass 16) |
| compose.md | Composed / baked in-match text: SELECT-bar words, in-match bubble sentences, name-entry marquee (pass 16) |
| ending-marquee.md | The ending marquee: three lines of drawn Japanese past END that no input ever opened |
| free-regions.md | Code-cave survey for the kifu-name engine slice (2026-12-08) |
| freeplay-panel.md | Free-play in-match side panel decode (pass 52) |
| graphics.md | Graphics format recon (tiles, palettes, tilemap) plus the per-subsystem sections |
| hikaru2.md | Hikaru no Go 2 kinship measurement (`romkin`), taken before the repo-structure decision |
| kana-hunt.md | The bitmap half of the leftover-JP hunt on the built EN cart (2026-11-29) |
| kifu-name.md | Kifu-summary name row: what clips, and why no TSV row can fix it (pass 100) |
| link-records.md | Static read of the whole link-dialog record table (pass 62; superseded by 63a/63b/64) |
| link-records-63a.md | Link-dialog records 4-7 lettered and proven on screen (pass 63a) |
| link-records-63b.md | Link-dialog records, painted half B (pass 63b) |
| link-records-64.md | Link-dialog record 3, the friend prompt (pass 64) |
| marquee.md | Name-entry instruction marquee (pass 20) |
| matchtabs-panel.md | match_tabs blue panel: 初心者設定変更 vs the EN "FIRST" (2026-12-11) |
| multiplayer.md | Multiplayer + match-setup screens, reachable cold from the title (pass 19) |
| name-entry.md | Name-entry mechanism and the ruling-36 boot patch, shipped by pass 70 |
| options-grid-strays.md | Options-screen grid strays: positive, tile-data and stage-reachable (pass 108) |
| options-plate-findings.md | Options-plate defects on the 0.7.9-candidate build (2026-12-11) |
| options-tilemap.md | Options-screen underline tilemap decode (pass 104) |
| text.md | Text engine recon: SJIS source of truth, control codes, pointer tables |
| text-pointer.md | How col 5 locates strings, the relocation that garbled pass 91, and the wb-queue verdict |
| tilemap-writer.md | The options-screen BG1 tilemap writer (pass 137) |
| tone-review.md | Tone & cohesion review of all shipped English text (2026-12-07, read-only) |
| tool-seam.md | The tool seam: this repo measured against the shared package |
| underline-blit.md | The options-screen underline blit (pass 102) |
| untranslated.md | Untranslated text still in the v0.3 build, and the pointer-reachable subset |
| upstream.md | Untracked inputs: upstream material and screenshots; fetch/verify/sha1s |
| vocabulary.md | One-line definitions of the pipeline nouns used across these notes |
| wb-overflow.md | W/B overflow: where the field-width cap comes from (pass 107) |
| graphics/ | Pair sheets (`<name>_pair.png`: JP control vs EN build) per the reviewer protocol; untracked |

Provenance (verified/guess) is marked inside each file's findings, per the convention above; this index does
not restate it. `hikago/` and `refs/` are untracked upstream inputs - see `upstream.md`.
