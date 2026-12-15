## Open bugs

2026-12-15 (pass 172, beginner_page, pre-existing - present in pre-fix shots): three drawn-text
defects on the beginner setup page, measured but not fixed:
1. Stray garble fragment at screen ~(137-161, 101-107) (above the black stone, left of OFF).
   Not inside any gfx_begpage RECORDS box; unknown object or tile aliasing - next step: locate the
   OAM entry whose box contains it (OAM dump parse in mgba_run needs the entry layout pinned).
2. WARNING word (canvas 0x4EF3A4, box x208 y72 32x64, 3 px cap set) renders as an overlapping
   unreadable stack: 7 letters at the 3 px pitch are ~41 px in a 32 px box. Needs a narrower set
   or a wider box (the box is the OBJ window; widening touches the tilemap).
3. JP left-edge vertical column (x~3-18, y~96-158) is erased on the built ROM with no EN replacement
   - verify whether the word belongs to a canvas the begpage stage clears, then repaint or restore.

2026-12-15 (pass 172 probe, same three bugs): VRAM upload bases at f13400 (built ROM, linear
payload upload assumption, base = vram_hit - payload_slice_offset): 初心 0x12a00, 設定 0x11000
(+0x11500/0x12900 copies), 目算 0x13600, ヒント 0x11780, 無 0x11680, 警告 0x10800, マル 0x10200,
表示 0x13000, 待 0x10c80, 有 0x10c00, 対局 0x11100, ON 0x12800, OFF 0x10700 (+0x13400 copy).
Suspicion for bugs 1 and 3: 警告's span 0x400 from 0x10800 overlaps OFF's span 0x400 from 0x10700
(0x10800-0x10b00 shared) - if the scene uploads both, the later upload clobbers the earlier's
tiles, which is exactly the class of defect that leaves one object garbled (fragment) or blank
(erased column). Next step: pin the OAM entry layout, list every object window box for the scene,
and match the fragment box and the erased column box to the record whose upload overlaps theirs;
confirm by dumping VRAM at two frames or by poking one upload off.

2026-12-15 (OAM-pin probe, bugs 1+3 resolved to a runtime misposition, not a VRAM clobber): OAM
entry layout pinned on the beg_page route dumps (work/qa/shots/jp/oam_13400.bin vs the EN build's
tr_en_*/op_en_* dumps; 128 entries x 8 B at 0x7000000): byte 0 = Y (bits 0-7), byte 2 = X (bits
0-7; byte 3 bits 14-15 = H/V flip), bytes 4-5 = tile number in bits 0-11, char address = 0x6010000
+ 32 x tile-number (dump offset = 32 x tile-number); byte 1 and the attr high bits carry shape/
mosaic (not needed for these defects). Validated against the pass-46 known windows: #9 待 (142,126)
and #8 った (174,142) tile-numbers 0x86C/0x864 -> 0x10D80/0x10C80 inside the 待った span, #10
設定 (98,142), #11 対局 (34,126) likewise land inside their record spans, #14 ヒント (2,94) 32x64
tile 0x11780, #13 無 (27,99) 32x16 tile 0x11680, #15 大 OFF (0,58) 64x32 tile 0x13200, #12
(59,99) 16x16 tile 0x11600 (blank canvas in JP and EN), ring row #8-#13 y180 x=40+32k / #14-#15
y196 x=8,40. The per-window block offset order inside a span (consecutive rows vs per-block) is
not fully pinned and does not matter here: both defect windows read single-record spans.
Artifact note: work/qa/shots/oam_13400.bin is
byte-identical (md5 5df65e3b) to the JP dump - it was taken on the JP ROM; the EN OAM evidence is
tr_en_12600..14200.bin / op_en_12200/12300.bin (md5 6842db41).
Bug 1 (fragment) and bug 3 (erased left column) share one root cause: the EN build writes wrong X
into OAM slots 12-15. JP static x = 59/27/2/0 (slots 12/13/14/15); EN static x = 119/129/139/149
from f12200 (before the page opens) through f14200; Y, attr and tile bases are identical in both.
EN's four values are the stride-10 family x = 79+10*(slot-8) that the EN build also holds for
slots 8-15 on the ring page (f9000: 79,89,99,109,119,129,139,149 vs JP 40+32k row and 8,40): on
the beg page EN rewrites slots 8-11 with table X but leaves 12-15 on the fallback stride-10 X
carried from the earlier scene chain. Consequences, matched to the measured boxes: slot 13
(y=99, EN x=129, 32x16, attr2 0xA8B4 -> tiles 0x11680-0x1177F, the 無/NONE canvas) paints at
(129,99)-(160,114) and slot 14 (y=94, EN x=139, 32x64, attr2 0xA8BC -> tiles 0x11780-0x11B7F, the
ヒント/HINT canvas) at (139,94)-(170,157): their ink union is the stray fragment (measured
(137-161,101-107), ink extends to x170: fragment rows 102-106 = slot 13's row 0 plus slot 14's
tile row 1 = HINT's lower half, EN ink 24-32 B/tile at 0x11800-0x1187F). Slot 14 absent from
(2,94)-(33,157) leaves the JP left-edge column unpainted in EN (JP dark px 1665, EN 0). Same root
also erases the big OFF word: JP (0,58)-(63,89) dark px 2844 vs EN 666, and the EN big-OFF canvas
0x13200-0x13400 holds only 48 ink bytes vs JP 289 (something earlier repainted it nearly blank;
flag for the stage owner) - with slot 15 misplaced to (149,58) EN shows no big OFF anywhere.
Not a clobber and not a misindex: slot 13 reads exactly the 無 record region [0x11680,0x11780) and
slot 14 exactly the ヒント region [0x11780,0x11B80); EN VRAM ink sits where the gfx stage painted
(NONE at tiles 1-3/5-7 of the mu canvas, HINT at tiles 4-11 of the hint canvas), so both windows
read their own record's payload. The 警告/OFF 0x400-overlap suspicion (0x10800-0x10B00) is cleared
as a cause of bugs 1/3: EN's 警告 ink at 0x10980-0x10B00 and OFF ink at 0x10700-0x107E0 are both
intact in VRAM; the overlap remains relevant only to bug 2's squashed WARNING (known shape defect).
Minimal fix candidates: bugs 1+3 (+ the big-OFF erase) are one fix - force slots 12-15 X to
59/27/2/0 at/after scene settle via a code-hook stage in the existing *_hook.tsv cave-trampoline
mechanism (pass 160/169 precedent); the fallback fingerprint (static x = 79+10*(slot-8), unique to
the EN build and to the ring/beg chain) makes the write intercept scene-safe if gated on the
fallback value or the beg-page scene. No gfx-stage fix exists: the mu/hint canvases are correctly
painted in place (VRAM ink verified), blanking them would remove NONE/HINT everywhere, and the
window X is runtime OAM, so repointing upload bases cannot move the objects. Bug 2 unchanged.

2026-12-15 (coordinator inline probe, bug 2 - description stale vs post-172 art): on the current
build (post pass 172) the beg_page f13400 shot shows WARNING as a legible condensed white-on-black
word at ~(209,101)-(237,114), not the described overlapping stack at (208,72); the JP base draws
警告 as two stacked kanji. And the ROM offset 0x4EF3A4 decodes in the BUILT rom (chunky, 4x8 tile
grid) to a solid white band with no lettering - it is not the word canvas there. Before dispatching
a repaint slice: re-identify the canvas on a live run (ROM offset + VRAM base + OAM window box),
re-shoot the current build, and confirm the squashed stack still exists; if the art is already
correct, close bug 2 as stale.

2026-11-21: review map live: text/script.tsv (3519 JP=>EN rows) — edit `en` column, rebuild; see docs/re/text.md §Script review. Generator tools/scriptmap.py; staleness gated by tests/test_scriptmap.py.

