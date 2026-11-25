# Untracked inputs: upstream material and game screenshots

Purged from git history on 2026-11-25 (`git filter-repo`, all refs): anything that is somebody
else's copyright, plus every screenshot of the game. They stay on disk as local inputs and are
gitignored under `.gitignore` ("untracked local inputs"). **Never `git add -f` them.** A fresh clone
has to place these files before `build.py` or the graphics stages can run; every gate that reads one
skips when it is absent, so `python3 -X utf8 tools/check.py` still passes on a bare clone.

## Upstream text patch (ricbit / macmillan333)

Homepage: <http://www.ricbit.com/mundobizarro/hikaru.php>

| file | sha1 | what it is |
|---|---|---|
| `patches/hikago_v0.3_text.bps` | `b479f9ef05850ed517e3d7e7ef0698a2abc9cba0` | the applied text base: base JP dump + this = the v0.3 English ROM `6fa52f27afcdaa9b8427d20be0a0661ce8fec931`, proven by `tests/test_text_patch.py`. Not a file upstream ships - it is the diff of `rom/Hikaru no Go (Japan).gba` and `rom/Hikaru no Go (English v0.3).gba`; rebuild it with `python3 -X utf8 tools/shared/tools/bps.py make <jp> <en> patches/hikago_v0.3_text.bps` if it is lost. |
| `patches/upstream/hikago-2017-07-18.zip` | `184c01d7c6e52ad657b293269c478fc2f7955e39` | upstream's older release (`_hikago.ips`, 1817 records; 1549 byte-identical to the build). Same lineage, do not mix wordings. |

## Upstream patch source: `docs/re/hikago/`

Their Java inserter and its data, from the release on the homepage above.

| file | sha1 | consumed by |
|---|---|---|
| `hikago.xml` | `5924407a8fe19c3b84ee5e0c6a624d255c18715c` | every upstream string and the address of its pointer; `tools/gfx_locsheet.py`, the wording in `tools/gfx_matchlabels.py`, `docs/text-index.tsv` provenance |
| `menu.act` | `e0a75a62cf0b72152f56b78b88845a185b7a87c1` | their scene-label action script; `tools/gfx_locsheet.py` takes its palette from it |
| `graphics/*.bmp` | (24 files) | their redrawn scene labels; `tools/upstream_gfx.py` diffs our stages against them |
| `*.java`, `README.md` | - | their inserter source and notes (the xml format is documented in `docs/re/text.md`) |

## Local-only shots and art (our frames, but frames of the game)

| file | sha1 | consumed by |
|---|---|---|
| `tools/plate_base.png` | `730ad66a1c50c090c56b90f2b0818b3dd59d83fa` | clean crop of the link plate strip; `tools/gfx_plate.py` reads its dark pixels for the plate colours |
| `docs/re/graphics/*.png` | - | the shipped/forced link-dialog frames the atlas painters read colour roles from: `tools/gfx_link.py --base`, `tools/gfx_linkmsg*`, `tests/test_gfx_link.py`, `tests/test_gfx_linkmsg.py`. Regenerate with `python3 tools/mgba_run.py ROM --route tools/routes/<name>.txt --shot F`; `docs/re/multiplayer.md` and `docs/re/link-records-63*.md` record which frame and which palette poke each record needs |
| `docs/re/refs/*.png` | - | Japanese reference screens behind the name-entry and story-menu walls |
| `tools/fonts/DotGothic16-Regular.ttf` | `3a42c2bb545806bfb5d25733cb0de183f466c2a9` | `tools/gfx_labelbands.py --font`; Google Fonts, OFL 1.1, <https://fonts.google.com/specimen/DotGothic16> (see `docs/fonts.md`) |
