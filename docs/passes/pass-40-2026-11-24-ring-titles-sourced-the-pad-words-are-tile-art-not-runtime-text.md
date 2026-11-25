## Pass 40 (2026-11-24): ring titles sourced - the pad words are tile art, not runtime text

- Pass 39's open question is resolved and half of it was wrong: the ring's node titles and the pad
  entry words **are OBJ tile canvases**, not engine-rendered text. `DISPCNT` = 0x1140 at these
  frames (bit 12 OBJ only, no BG plane, no window) - nothing on the 対局設定 screen is text.
- What made them findable: `tools/objmap.py --runs` (per-OBJ **contiguous** ROM source) with
  `--rom-pool 0:0`. The pass-39 probe matched one 8x8 tile at a time inside 0x3C0000-0x520000, which
  scatters the hits; the DMA unit is a whole cell and the banks sit above 0x4EB000.
- Titles (OBJ pal bank 2, upper nibbles 8-15; one 32x16 canvas = two kanji): 盤面選択 =
  0x4EB50C + 0x4EB40C, 手番選択 = 0x4EB72C + 0x4EB62C, 手合割設定 = 0x4EB9D4 + 0x4EB8D4 +
  0x4EB854 (half-height tail cell), コミ設定 = 0x4EBE9C + 0x4EBD9C, 自動設定選択 = 0x4EC4EC +
  0x4EC3EC + 0x4EC2EC (wraps to two lines), 演出表示切替 = 0x4EC1C4 + 0x4EC0C4 + 0x4EBFC4 (two
  lines), 初心者 page 対局 = 0x4F0964. The handicap pad's title is 手合割設定, not 置き碁選択.
- Pad entries (OBJ pal bank 1, the bank the shipped value plates already use): board pad 九
  0x4EC60C, 十三 0x4EC6F4, 十九 0x4EC8BC; colour pad 黒番 0x4ECA84, 白番 0x4ECC4C, ニギリ 0x4ECE9C,
  無 0x4ECE1C. Confirmed still Japanese on the shipped build (shots `work/gfx/p41/ent/`): the patch
  only covers the ring's value plates.
- Handicap/komi **digit stones**: 16x8 half-stones contiguous at 0x7F12C8 / 0x7F1360 / 0x7F13F8 /
  0x7F1490 / 0x7F1528 / 0x7F15C0 / 0x7F1658 / 0x7F16F0 / 0x7F1820, records striding 0x98 through a
  table at 0x7EF000-0x7F1900 - the family that also holds the painted GAME/START buttons. The
  numerals are Latin in JP, so this is a `kept-jp` row, not work.
- Index rows: `gfx.match.padtitles`, `gfx.match.padentries` (`open`), `gfx.match.padstones`
  (`kept-jp`); `docs/text-index.md` regenerated. Write-up: docs/re/graphics.md, "Match-setup ring
  pad titles, pad entries and digit stones".
- Paintable with the existing stage machinery: yes. Entries are bank 1 nibbles 1-7 - exactly the
  ink convention `tools/gfx_matchlabels.py` uses - and the titles are the same canvases with ink
  shifted to nibbles 8-15. Two rules: every word has independent copies (選択 x3, 設定 x2, the 定
  half x4) that all have to be repainted, and none of these canvases' tiles occur anywhere else in
  0x300000-0x800000, so there is no `gfx.match.deadtwins` trap.
- Next slice (gfx stage): lay the English words out across each pad's cells (2 kanji per 32x16
  cell, so "HANDICAP SETUP" spans the title's three cells rather than replacing one), and pin the
  DMA source of the handicap title's trailing 定 lower half before painting that pad.
- Tools: `objmap.py --runs`, `gfx_blocksheet.py --pal/--bank` (reads a canvas run out as a word with
  the frame's palette). Routes `tools/routes/{match_ring,match_setuppad,match_titles}.txt`; shots
  `work/gfx/p41/{jpt,jpt2,ent}/`, `canvas_words.png`, `title_crops.png`.

