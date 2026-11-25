## Pass 53 rank hunt (2026-11-25): the SRAM layout, and pass 50 reversed
- Worker `RankSeed` (1h26m): banner **not** reached, both levers failed, but the first failure now has a
  mechanism. The save is `ABBACKUP` + a checksum table `0x0104`-`0x01FF` (one byte per `0x80` block, entry
  `k` = `sum(block k) & 0xFF`, blocks at `0x0200 + 0x80k`) + the blocks: `0x0200` settings, `0x0280` player
  stats, `0x1080` record list, `0x1600` kifu, `0x6880`/`0x6900` profile, `0x6C00`/`0x6C80` last match.
  **`0x00121` is table entry `k=29`, not rank points** - it tracks banked *records* (77 after one win, 78
  after an unfinished second match), which is why hand-patching it "reverted". Pass 50's validator story
  was patching a table byte.
- `tools/mgba_sav.py` recomputes the table after every `--set`, so a patched block survives the loader -
  checked against pass 53's real 32 KiB dumps: 0 stale entries, so the sum rule is right. Clamp to the
  buffer length added (`tests/test_mgba_sav.py` now covers both).
- New tools: `tools/pcbreak.py` (route, then single-step to a PC; registers, caller PCs, RAM-pointer
  hexdumps), `tools/ss_disp.py` (DISPCNT / BG / WIN registers from a warped state), `tools/routes/idle.txt`,
  `tools/routes/rankup3.txt` (save-present boot into a live match - its header records that the AI never
  resigns there, so wins do not stack: win9's move block is tuned to a fresh-profile opponent).
- On-screen measurements: 個別データ on the player's own profile is the **rank oracle** (`Rank ★`,
  `Total 1W 0L 0D`, `work/gfx/p53/recp_sheet.png`); the score card prints both players' stars, so a fresh
  profile has 0 and **one win = one star**. The 0->1 promotion never loads `0x4FFF04`: 0 signature hits in
  43050 frames, and the detector chunky->planar-converts, so it would have seen the art. No absolute
  immediate points into `0x084FE000`-`0x08501000`; neighbouring canvases are fetched through a pointer
  table at `0x4C07B4` / `0x4C0804` / `0x4C0824`. Full write-up: `docs/re/graphics.md` §Rank-up banner.

