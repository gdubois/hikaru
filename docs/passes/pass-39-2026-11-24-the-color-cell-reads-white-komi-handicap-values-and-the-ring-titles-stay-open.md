## Pass 39 (2026-11-24): the COLOR cell reads WHITE; komi/handicap values and the ring titles stay open

- Shipped repaint: setup-values **COLOR** cell `白番` -> **WHITE**, the mirror of the pass-2x
  `黒番`/BLACK cell. Painter record `("白番", 0x4E769C, 0x400, [(0,192,62,4,8)], (2,2,30,62))`
  in `tools/gfx_matchlabels.py`; the cell reloads from canvas 0x4E769C, sibling of the 黒番
  canvas 0x4E729C (chain listed on `tools/routes/match_values.txt` at `color_conf` f25880,
  0x4E769C..0x4E7A7C). New route `tools/routes/match_color.txt`: `match_start` prefix, then
  `right right` onto D(172,80)=手番選択, `A` opens the pad (黒番/白番/ニギリ), `down` steps to
  白番, `A` commits; the top plate cell (192,62) reloads. OAM/VRAM/palette dumped at f13460
  (`work/gfx/p40/color/plate_f013460_*`). The 4x plate crop reads **WHITE** in the family's
  outlined style, ring cursor at left; the size sheet (f11200/f14080/f15340) still reads
  9 / 13 / 19 over BOARD, so the stage change did not disturb the shared 九 block.
- Gate on build `c73ad1ca…`: `check.py` 75 passed / 1 skipped (22 label rows + the colour row);
  battery 15 rows - SAME boot/archive/title/modes/hub, DIFF name_entry 2436, name_warn 2173,
  options 2457, crt_record/record_games/record_details 5392, match_setup 9878, multiplayer
  10090, freeplay 1951, match_tabs 3937. multiplayer (link menu, reuses the 九 block) is
  unchanged, which closes pass 37's "not re-checked" caveat.
- **Komi values other than 5.5 and handicaps beyond 無 are deliberately left unpainted.** The
  blocks are recorded - 0x4E9B14/0x4E9B34, 0x4E9E14/0x4E9E34, 0x4EA014/0x4EA034/0x4EA054,
  0x4EA494 - but the canvas is 32x16 while the digit cell is 32x8 and the canvas->value mapping
  was never pinned; negatives light a 16x8 minus at (8,106). Painting an unmapped block ships a
  wrong komi. Ladder route `tools/routes/match_commits.txt`. shortcut: the earlier h1..h8
  handicap ladder walked off the ring; the valid leg is `D-down->E`.
- Ring/pad **titles** are neither v0.3 text nor the painted family (probe, mine): `盤面選択`,
  `手番選択`, `コミ設定`, `置き碁`-as-title and `演出表示切替` do **not** occur as contiguous
  SJIS anywhere in the JP ROM, so they are not ordinary text records. The pad entry words are
  SJIS but the copies v0.3 patched are dialogue ones: `黒番` 357 hits (0x06850C -> "B"), `白番`
  9 (0x068514 -> "W"), `ニギリ` 5 (0x279C84 patched, 0x2D9B85 left JP), `置き碁` 4 (3 patched).
  `docs/re/hikago/menu.act` is a 768-byte tile bitmap, not a string table. `objmap.py` on the
  f13460 pad dump finds no ROM match in 0x3C0000-0x520000 for the pad cell tiles (two tiles hit
  0x3F3388 / 0x4DCA68 / 0x4DCFA8). So the ring titles + pad entries sit in an unmapped table or
  art - the next RE slice, not a gfx stage we can paint today.

