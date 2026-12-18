## Pass 212 (2026-12-18) - Record panel cold route on both ROMs - committed EN build poisoned by the uncommitted record_hdr_hook stage

Slice: RecordRouteReach - no routed tour observed the record scene, so the Class A
record-header hook (pass 210) had no scene gate to derive and no surface to prove on.
This pass lands the cold route, and in the course of proof it attributes the EN
black-freeze that pass 210's addenda could not separate from route failure.

### What landed

- `tools/routes/record_panel.txt` - cold route to the Match Record panel (JP 対局記録 /
  EN RECORDS), the Name/Rank header surface. Title prefix shared with `crt_record.txt`
  (900 idle, A, 3600, START f4520), then the hub walk from a SEEDED NAMED SAVE instead
  of typing at the name pad: 1400 idle to a settled hub (f5000), crt_record's glove nav
  (4 left + 2 up taps at 150-frame spacing, >=100 idle per tap,
  docs/re/graphics.md "Room-hub navigation"), A on the CRT monitor at f6960, panel
  stable f7400-f9600, B at f9660 exits to the hub by f9900. Run with
  `--sav work/routereach/rec8.sav` (named save copied fresh from `work/gfx/p140/name8.sav`
  each run; mgba_run writes SRAM back).
- Why the save seed: a blank-SRAM cold boot forces name entry before the hub exists,
  and on the current chain that scene is dead on EN (below). A named save skips name
  entry entirely, which is the natural returning-player flow and the only flow the
  poisoned build survives. `crt_record.txt` is left untouched: it is still the no-save
  JP-base proof (panel by f8400, re-confirmed this pass) and would be the clean-build
  EN route too.

### Proof (vision-read, decision 53)

JP base, `rom/Hikaru no Go (Japan).gba` + rec8.sav, `work/routereach/rp_jp/`, `rp_jp2/`:
hub f5000-f7000; f6600 glove on monitor; f7000 transition (hub, glove top-left);
panel stable f7400-f9600 (md5 8cc0b6 across 8200/9600); f8200 read: 対局記録 panel,
名前 AAAA / ランク ★, 通算成績 1勝 0敗 0分, 詰碁正解 0% ゲーム達成 3%, buttons
個別データ/棋譜/終了; f9900 post-B hub (md5 f6d7ae).
EN, hook-free chain: the committed build minus the four hook-gate bytes (diagnostic
`work/routereach/en_unhook.gba`; see attribution), same route + save,
`work/routereach/en_rp/`: panel stable f7400-f9600 (md5 31ff048e95 across 7400/8200/
8600/9600); f8200 read: RECORDS panel, header row reads `N` at far left + `/Rank` +
star at far right with NO name value rendered - the Class A defect surface, baseline
for the header slice; Total 1W 0L 0D / Tsum. 0 Comp. 3%; buttons DETAILS/GAMES/END.
f9900 post-B hub (md5 f6d7ae, identical to JP's post-B frame). No-save variant on the
same copy (`work/routereach/en_unhook/`, crt_record): name pad f4600-f6000, panel f8400
- the hook-free chain reaches the panel both ways.
EN, committed CLEAN build sha1 5615aef9 (Main's 2026-12-18 rebuild, hook row
unregistered), same route + save, `work/routereach/en_clean/`: panel stable
f7400-f9600 (md5 31ff048e95 - byte-identical to the hook-free copy's frames, the hook
being the only delta), f8200 vision-read: the same clipped `N` + `/Rank` + star header,
Total 1W 0L 0D, Tsum. 0 Comp. 3%, DETAILS/GAMES/END; post-B f9900 hub (md5 f6d7ae).
On the clean build the no-save flow also reaches the panel (en_unhook shots above are
that byte-stream), so crt_record.txt is viable on EN again once the hook stays out.
Enter/exit pins: enter = A on monitor f6960 (frame before: f6600 hub glove-on-monitor,
md5 ad71db on both ROMs; frame after: f7000 transition, md5 4db069 on both); exit =
B f9660 -> hub f9900.

### Class A header baseline (for the hook slice)

EN panel header line 1 renders `N` + `/Rank` + star only: the Name label is clipped to
one glyph and the name value never renders, while JP renders 名前 AAAA on the same line.
With the 8-char-cap save the Name value is AAAA (the buffer holds 4 chars,
name_type4.txt). No-save EN shows the same clipped header with Total 0W 0L 0D.

### Attribution: the committed EN build is poisoned by the uncommitted hook stage

- Byte check: `build/Hikaru no Go (English).gba` (built 2026-12-18 12:42) carries
  `7a f0 5a bd` at ROM 0x25478 (the B.W scene gate) and cave code at 0x9FF30 where the
  JP base has `60 68 01 30` / zeros - `patches/record_hdr_hook.tsv` is registered by the
  in-tree (uncommitted) `tools/stages.py` diff, so build.py applied it even though the
  repo rule is "do NOT commit/ship as-is".
- Committed build, EN, every variant that presses START dies at name entry:
  `crt_record` black f4800-f11600 (`work/routereach/en1/`, `en2/`), START-only with no
  further keys black f4600-f11000 (`work/routereach/en_so/`) - not key timing.
  Seeded save skips name entry (hub at f5400-f7400, `work/routereach/en_sav/`) but the
  panel open (A on monitor) black-freezes anyway: hub f7000, black f7400-f9600
  (`work/routereach/rp_en/`, f7400 vision-read pure black) - the wrong gate hits the
  panel scene too, matching pass 210's "gate hits name entry, corrupts it" one step
  further: it corrupts the record scene as well.
- Diagnostic: same build with only the 4 gate bytes restored to JP-base bytes renders
  name entry AND panel (shots above). Attribution closed: the gate branch is the
  corrupter on both scenes.
- JP base is unaffected (no stages apply to it): crt_record no-save reaches the panel
  by f8400 (`work/routereach/jp1/`), contradicting pass 210 addendum 1's "JP-base probe
  chain never leaves the title" - that chain was dbg.gba, not the bare base.

### Dead ends / measurements kept

- EN no-save on the committed build: black from f4600 (name entry) - en1/en2/en_so.
- EN with save on the committed build: black from f7400 (panel open) - rp_en.
- pass-210 ring-probe chains: both invalid for reachability (JP chain = dbg.gba, EN
  chains carry the hook); this pass supersedes them with the bare-base and restored
  copies.
- Hub glove entry position with a seeded save equals the post-name-confirm position
  (same md5 hub frames on both ROMs), so crt_record's nav taps transfer unchanged.
- No reusable tool added by this slice (hunt was mgba_run + vision reads); shot dirs and
  `en_unhook.gba` stay under `work/routereach/` as the probe record.

### State at hand-off

Route + this entry commit green. EN panel proof stands on clean build 5615aef9; the
poisoned-build measurements stay as the attribution record and as the reason the route
seeds a save on the current chain. Main was messaged with the poisoning at proof time
and rebuilt without the hook row (patch moved to work/qa/record_hdr_hook.tsv; the row
re-registers when Class A derives the gate).