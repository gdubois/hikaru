# Hikaru no Go (GBA) English translation

Unofficial English fan translation of **Hikaru no Go** (GBA, Konami, Japan-only): the source
text and tools that build the patch.

The original English patch (v0.3, by the RHN team - <http://www.ricbit.com/mundobizarro/hikaru.php>)
covered the dialogue and menus. This project finishes the job: every piece of in-game text that
is *drawn as graphics* is redrawn in English (menu chrome, tabs, panels, bubbles, marquee,
match-setup pads, link screens), the text the v0.3 patch missed is inserted on top of it, and
the name-entry keypad boots on the A-Z 0-9 grid instead of Japanese kana.

**Just want to play?** See "Install" below. This repository holds no game data you can play;
you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow,
crashes. Attaching a savestate helps most.

## Install

1. Dump **Hikaru no Go (Japan).gba** (8 MiB, SHA-1 `a96299f55026b959ed806bff0fb4a440d33e65af`).
2. Apply **`hikago_en_gfx_addendum.bps`** from [Releases](../../releases) to your dump.

The addendum is a **complete** translation patch: it already carries the upstream v0.3 dialogue
translation plus every graphics redraw, cut as one self-verifying file against the bare Japanese
dump - so you do **not** apply the v0.3 patch first. A `.bps` patcher verifies the source CRC, so
it rejects a wrong base rather than patching it incorrectly. Any GBA patcher works (e.g.
`fliip/beat`, LunarIPS). If you are rebuilding from this repo, the patched ROM is produced
automatically - see below.

The latest addendum is **v0.7.12** (2026-12-19); it supersedes v0.7.11 and every earlier build.

## Translation status

| Part | Status |
|---|---|
| Dialogue, menus, system messages | Translated (v0.3 text + our second-set overlay) |
| Text drawn as graphics (menus, tabs, panels, marquee, bubbles, pads) | Redrawn in English |
| Title screen, logo, brush-kanji splashes, decorative signage | Left in Japanese (deliberate) |
| Name entry | A-Z 0-9 keypad; kana modes removed and the three dead mode buttons blanked |
| Name-pad confirm key | Redrawn as `OK` |

Known issues: see [Issues](../../issues).

## Build your own patched ROM

Needs Python 3.12+ and your own dump of the Japanese game.

```sh
git clone --recurse-submodules https://github.com/gdubois/hikaru
cd hikaru
# copy your dump to: rom/Hikaru no Go (Japan).gba
#   (8 MiB, SHA-1 a96299f55026b959ed806bff0fb4a440d33e65af; the build refuses any other dump)
python3 -X utf8 build.py   # -> build/Hikaru no Go (English).gba  (applies v0.3 + all our stages)
python3 -X utf8 tools/check.py   # tests + text lint
```

## What's here

| Path | What it is |
|---|---|
| `text/` | Every text slot: Japanese and English, one TSV per pointer table. Translation fixes go here. |
| `patches/` | Byte-swap stages (the v0.3 text diff, graphics redraws, the name-entry keypad patch). |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain: extract, insert, paint, lint, emulator QA, release. |
| `tests/` | pytest suite (ROM-dependent tests skip when the ROM is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md` | Rulings with their reasons; current progress and open bugs. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text is Konami's and is included
only so the translation can be checked against it. Hikaru no Go is (c) Konami; this project is
not affiliated with them. Do not share patched ROMs.

The translation was made with extensive AI assistance (Qwen-3.8-Flash-Next). Corrections are
very welcome.
