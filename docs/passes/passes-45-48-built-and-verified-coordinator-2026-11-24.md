## Passes 45-48 built and verified (coordinator, 2026-11-24)
- Build `a77cfa31bbd8ad22affbae1e54b8196c53f99298` (free now 0x7fc78b), `emu.py --smoke` ok.
- The battery was blind to two of these passes: `qa_tour.SCREENS` gained `komi_values`
  (`match_komimap` f18060), `hcap_values` (`match_hcapmap` f23520) and `beginner_page`
  (`beg_page` f13400) - the ring's value cells are off-screen at every older frame and no
  route reached the beginner page at all. Now 18 screens: `komi_values` DIFF 8986 px,
  `hcap_values` 7961 -> 8998 px (the +1037 is pass 48's title), `beginner_page` DIFF 8458 px,
  and the built-ROM shot reads `BEGINNER SETUP` / `COUNT` / `NORMAL` / `TERRITORY` /
  `HINT NONE` / `OFF WARNING` / green `GAME SETUP` / `UNDO` / `YES`.
- **Open bug, from that same shot**: `gfx.match.padtitles` is marked `painted` and its ranges
  already contain `0x4EC3EC+0x100`, `0x4F0864+0x100`, `0x4F0964+0x100` (the ring-centre
  `対局設定`), yet the centre word still draws JP on the built ROM. Either the live copy is a
  twin outside that list or the canvas is wider than `0x100` (4 kanji, not 2). The row is an
  over-claim until that is proven; being fixed as its own slice.

