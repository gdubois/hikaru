## Repro 189 erase dialog
ERASE DATA confirm dialog + in-game dialog surfaces (2026-12-17).

REPRO ONLY (no build/, no ROM/TSV edits). Cold boots under WSL mGBA via
`tools/mgba_run.py` on `build/Hikaru no Go (English).gba`; every step shot read with
vision; warp looker cross-check via `tools/mgba_warp.py`.

Routes (owned by this pass): `tools/routes/repro_erase.txt`, `tools/routes/repro_dialog.txt`.
Shot dirs: `work/gfx/p189/repro_erase/`, `work/gfx/p189/repro_dialog/`.

## Route 1 — repro_erase (title selector -> ERASE DATA confirm)

| step | route action | shot | vision verdict |
|---|---|---|---|
| 1 | boot hold | repro_erase/Hikaru_no_Go__English__gba_f001200.png | Saito portrait + kanji splash; no text surface; clean |
| 2 | title idle | ...f004550.png | selector bar `start | option`, star on START; clean |
| 3 | RIGHT | ...f004660.png | star moved to OPTION; input registered; clean |
| 4 | A on option | ...f004800.png | options plate RENAME / ERASE DATA / END, yellow cursor on ERASE DATA; clean |
| 5 | plate hold | ...f005000.png | same plate, cursor steady; clean |
| 6 | A on ERASE DATA | ...f005200.png | confirm box opens, typewriter mid: `Initializing the backup. The` / `dat`; wrap correct (zoom_f5200.png); clean |
| 7 | settle | ...f005400.png | DEFECT D1: L1 `Initializing` + crushed overlap run + `the`; half-height squashed middle run; L3 `are you sure?` with double-drawn `sure` |
| 8 | hold | ...f005700.png | same layout, static; D1 |
| 9 | late hold | ...f006100.png | same (zoom_f6100.png); D1 |
| 10 | warp state f=1 | ...f000001.png + zoom_warp_f1.png | identical overlap from the save state; D1 (see warp cross-check) |

## Route 2 — repro_dialog (match intro speaker dialog)

Prefix = match_start.txt lines 11-85 VERBATIM (ring confirm ends f16040). CAUTION: a
retyped prefix shifted the timeline ~500 frames and fake-"clean" settled frames; the
file is now pinned verbatim.

| step | route action | shot | vision verdict |
|---|---|---|---|
| 1 | curtain | repro_dialog/Hikaru_no_Go__English__gba_f016140.png | GAME START curtain over ring; clean |
| 2 | A x1 +350 | ...f017390.png | L1 settled `Akari "Alright, I'll do my` / `best`; speaker cyan, narrow half-width pitch; clean |
| 3 | line transition | ...f017700.png | box + portrait absent (~400 f), board behind with star ghost; transition flash, observed not defect |
| 4 | A x3 +350 | ...f018230.png | DEFECT D2: L1 `Akari "Tsutsui taught` clean; half-height squashed overlap run in middle; L3 fragment `re important:` |
| 5 | A x3 +520 | ...f018400.png | same layout, static; D2 |
| 6 | idle | ...f017900.png | no dialog; board + star ghost; clean |
| 7 | post-dialog | ...f019000.png | board live, vertical scene band `W3 — 7`; clean |
| 8 | end | ...f021560.png | board live; clean |

Speaker-name check: every dialog speaker name renders cyan at narrow (half-width) pitch
(f017390, f018230) — the pass-188 full-width-wide-pitch class is NOT present.

## Warp cross-check (looker only)

`python3 -X utf8 tools/mgba_warp.py <rom> work/gfx/p189/raw/erase_data_borked.ss0 --shot 1`
-> repro_erase/Hikaru_no_Go__English__gba_f000001.png (+ zoom_warp_f1.png): the borked
state's dialog shows the SAME overlap as the cold settled frames (f005400-6100). The
overlap is therefore NOT a save-state artifact — it is the settled render of the row,
reproducible from cold boot. (The user's quicksave merely preserved it.)

## Defect list

D1 — ERASE DATA confirm dialog: settled layout overlaps/crushes. Source row
`text/script.tsv:1791` = `0x2d3520`
(`Initializing the backup. The data will be completely ↓erased - are you sure?`).
Typing frames wrap correctly (f005200); the settled pass collapses slot 1's remainder
into a crushed overlap on L1, squashes the middle segment to half height, and drops
`erased -` while double-drawing part of `sure` on L3. Evidence: f005400, f005700,
f006100, zoom_f6100; warp f000001 + zoom_warp_f1. Cold + state agree.

D2 — match intro line 2 settled squashed middle. Source row `text/script.tsv:3004` =
`0x314d34` (`ⅢAkariⅠ "Tsutsui taught↓me that the opening↓stones are important.`).
Evidence: f018230, f018400. Line 1 of the same intro (row `0x3148ad`, script.tsv:2989,
one short ↓ slot) settles CLEAN (f017390), so the defect tracks rows whose slots
overflow the box's line budget (3 slots / long slots), not the speaker token itself.

D3 — door exit dialog overlap: ONE-OFF OBSERVATION, route lost. Row
`text/script.tsv:402` = `0x282550` (`The game is ending. ↓Please turn off the power. ↓Press B: Return to title`).
Earlier in this session the r4-run shots f009000 (Exit bubble, clean), f009500 and
f010000 (L1 `The game is ending.`, L2 `Plea` + crushed overlap, L3 `Return` + overlap +
`to title`) were vision-read from the door surface. Those PNGs were overwritten while
reconstructing the door route, and no derived cold route reaches the surface: seven
probes (cursor on door hotspot verified by shot; A, B, repeated A, leave-and-reapproach)
were all inert on the current build. Trigger unknown; coordinator decision needed
(re-derive trigger, or drop D3 pending user repro).

## Non-defects observed

- Line-transition flash (f017700): dialog box + portrait hidden ~400 frames between
  speech lines; engine transition, present in base flow.
- Scene lettering vertical band (`W3 — 7`, f019000/f021560): rotated kept-JP band,
  renders clean.