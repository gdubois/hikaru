## Pass 121 (2026-12-09): the lesson band is unreachable and composed from undecoded HG containers

Slice: LessonRoute (dispatched 2026-12-09). Goal: reach the story-lesson panel by key route and
localize the drawn ルール band (`gfx.tutorial.rulesband`), the last Japanese drawn surface.

## Reachability: negative, with a cause

`tools/routes/lesson_panel.txt`: save-resume preamble on the seeded win9 save, A at the desk
monitor starts the classroom intro conversation, a 20-tap A-march completes it, then A at every
hub object (monitor, magazines, keyboard area, bed, dresser). The band never appears. The story is
**intro-locked**: the intro conversation ("Hikaru meets Sai, come to my house and play") is the
only story trigger, every hub object replays the same intro, and a full menu/options sweep plus a
40k-frame map walk with dense band scans found no other entry
(`work/gfx/lesson/lp_sheet.png`, `cr_sheet.png`, `menu_sheet.png`, `opt_sheet.png`). Raw
band-signature hits at f3000 (tower splash) and f5000+ (hub window/poster) are confirmed visual
false positives. Same gate class as the rank banner and the tsumego screens: the lesson panel is
a late-story beat; the user's PNGs come from a manual playthrough.

## Tile negative re-verified with a positive control

`tools/shot_tilefind.py` matches the dialog font in the same screenshot (cells 94+ -> ROM
`0x06A8AC`-`0x06ABxx`) while the band boxes (185,0,48,16) and (176,0,48,16) return zero
assignments; `tools/maskvec.py` at 4 and 8 bpp, all 24 palette assignments, both nibble orders,
dihedral-8, whole 8 MB ROM: no hit within tol (best mismatch 1). The 8 px font atlas is ruled
out a second time (first close: the band face is 11 px, geometry in `docs/re/graphics.md`
§Rules band). The band scanner used across the rb/rb2/lesson tours is promoted to
`tools/bandscan.py`.

## The lead: the event record names the band's containers

The book/lesson event scripting lives at `0x2D51A4-0x2D5800` (TOC `1. 囲碁とは 2. 基本ルール
3. 基本戦法 4. テスジ` at `0x2D541E+`, entry `4-5. 鶴の巣` at `0x2D551E`, lesson dialogues at
`0x2ECD3E/0x2ECF43/0x2ECF68`). The event record at `0x2D5150-0x2D5164` holds four graphics
pointers into the HG container system:

| pointer target | type | note |
|---|---|---|
| `0x5364BC` | `48 47 06` | metrics-style records {01,0A},{02,0B},{03,0A}, widths 10-11 px = the band face |
| `0x4492CC` | `48 47 02` | undecoded shape, `cd cd` markers |
| `0x48CD94` | `48 47 05` | undecoded row-offset table (0x10..0x70 step 0x10) |
| `0x324890` | `48 47 03` | palette ramp, 32 colors; index 1 = (57,65,74) ~ the band ink (57,57,74) |

The ramp's ink-index match ties the band's palette to this event's asset set: the band is
composed at runtime from these containers. That is the concrete "where the band comes from"
answer available without decoding the HG pixel codec.

## Verdict and unblocks

Nothing ships: no stage byte can be proven on a screen no route reaches. Three unblocks,
cheapest first: (1) a savestate of the lesson panel from a playtest - `tools/mgba_warp.py` then
proves any staged art on-screen; (2) the story-unlock flag poked through `mgba_run --poke` so a
route reaches the panel; (3) decoding HG type-02/05/06. The text-index row keeps its new
evidence and unblocks; `text.tutorial.nameline`'s on-screen-proof note is corrected to match
(the route will never come; build bytes + name-table read are its proof).

Checks: `textindex --check`, `splitstatus --check`, `check.py` green. Probes and sheets:
`work/gfx/lesson/`.