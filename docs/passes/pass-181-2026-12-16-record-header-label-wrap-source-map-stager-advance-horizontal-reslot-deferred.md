## Pass 181 (2026-12-16): Record header label wrap source map - stager advance horizontal, reslot deferred

Worker: LabelBoxReSlot. Scope: RE the draw path of the records line-1 label cell (`text/script.tsv`
0x68418, JP 名前, EN stopgap `N`) and fix the per-glyph-line staging so a multi-glyph EN label
renders on one line. Outcome: full source map landed, fix NOT landed within budget; stopgap `N`
stays shipped, the undo to `Name` is deferred to the pass that lands the reslot.

### Source map (confirmed by disasm + live dumps, all addresses = ROM offset 0x080285xx region)

- Row array: base `0x02010838`; the records line-1 label row is entry 0 at `0x02010894`.
  Per-entry layout (halfwords from +0x0c): `+0xc/+0xe` tilemap put coords (live: 89, 6),
  `+0x10` bank/slot multiplier (live 0), `+0x12` cap, `+0x14` pattern-bank select (live 0),
  `+0x16` limit, `+0x18`/`+0x19` bytes, `+0x1a` flag bits. Producer = function at `0x08028480`
  (writes `+0` staged buf, `+4`, `+8` source string ptr, the field halfwords, `|= 0x13` into
  `+0x1a` at `0x08028520`-`0x08028532`).
- Live field dump (frame 6000, route crt_record, Mesen on WSL2, `work/gfx/p181/exp/dr_6000/`
  vs `dr_jp/`), label row only entry in the array at that frame:
  EN `Name `: buf `0x020055a4` `+8` `0x0200dff8` `+c/+e` 89/6 `+10` 0 `+12` **8** `+14` 0
  `+16` **0x20** `+1a` 0x10; JP 名前: identical except `+12` **4**, `+16` **0x10**.
  cap = 2x glyph count, lim = 8x glyph count - the only EN/JP field deltas are glyph-count
  scaling, i.e. the row fields themselves do not encode the wrap.
- Stager = function at `0x08028590`, per frame, bit0-gated (`+0x1a` bit0): glyph loop
  `0x080285e6`-`0x080285f6` budgets `sb` against `+0x12`/`+0x16`; per-glyph OAM slot write at
  `0x080285fc` (slot base `0x02010b34 + f(+0x10)*8 + sb*8`); advance at `0x08028694`:
  `flag bit3` set -> `Y += slot[1]`, clear -> `X += slot[0]` (slot[0] = 8 half-width / 16
  full-width from the glyph width class at `0x08028c50`). Live flag bit3 is CLEAR for the label
  row (0x10/0x11) -> this stager lays the label glyphs HORIZONTALLY. The observed per-glyph-line
  staging is therefore NOT produced by this advance path.
- Tilemap pass = function at `0x08028758` (stride 0x1c loop, bit0 + bit1 gated, puts via
  `bl 0x561c` at the row's `+0xc/+0xe`); per-frame bit0 setter at `0x08028b70`.
- Hook site used for experiments: `0x080285D6` (inside the stager glyph loop; free run from
  `patches/beg_oam_hook.tsv` trampoline `0x08072674` region ends `0x08072760`).

### Experiments (all on `work/gfx/p181/scratch_base.gba` replica + scratchbuild variants)

- OAM slot bank + row table dumps at f9500: base (no hook) vs hooked runs byte-identical ->
  the pass-174 cave gate (cap 2 / lim 8 / flag 0x18 signature) never matches the label row
  (live cap 8 / lim 0x20 / flag 0x10), so the cave is not the wrap source either.
- `work/gfx/p181/make_label_slot_tsv.py` modes jp/nb/rank/nob + a `+0x10 = 8` stride rewrite:
  shots `work/gfx/p181/exp/jp2/`, `nb2/`, `rank/`, `nob/`, `sw_*/`: every variant renders the
  single-glyph blob (stopgap `N` state) or no visible change; the stray-glyph-above-Total row
  disappears under the OLD gate signature (cap2/lim8/flag18) but the label row itself never
  re-lays out under any field rewrite at `0x080285D6`.
- Conclusion: the per-glyph-line staging of a multi-glyph EN label comes from a producer/consumer
  not reached by rewriting the row struct at stager time (candidate: the tilemap pass or the
  0x08005E18 staging cave's consumer of the `+0xc/+0xe` entries). Not pinned within budget.

### Ops facts (for the next session)

- Mesen on WSL2: `tools/mesen/mesen` needs `DOTNET_ROOT=$PWD/tools/dotnet` (vendored dotnet) or
  it fails silently; `tools/mesen/Mesen.exe` is a symlink into squashfs-root/AppRun; the
  private copies under `work/gfx/*/_mesen/` are Linux ELF. Emu probe reads of GBA EWRAM via
  `emu.memType.gbaExtWorkRam` are 0-based (subtract 0x02000000).
- `work/gfx/p181/exp/dump_rows.lua` (FR-var row-array dump) and `dr_base2/`/`dr_5500/`/`dr_6000/`
  /`dr_jp/` dumps are kept as probes.

### Hand-back state

- `text/script.tsv` 0x68418 stays EN `N` (pass-180 stopgap). The assignment's undo to `Name`
  is deliberately NOT taken: without the staging fix, `Name ` re-introduces the stray-glyph
  defect on the shipping chain (pass-180 measured it). Next step: pin the wrap producer
  (tilemap pass / cave consumer of `+0xc/+0xe`), then reslot to the JP two-kanji width and undo.
- `work/gfx/p181/make_label_slot_tsv.py` stride rewrite reverted; `patches/p181_record_label_slot.tsv`
  removed (unlanded experiment). Tree otherwise clean at hand-back.

## Closing section (2026-12-16, LabelWrapProducer): wrap producer falsified as stage-TSV fixable - no field/table entry in the tilemap-pass surface carries the second line's y; stopgap `N` stays
### Poke battery (scratch ROM `work/gfx/p183/scratch_name.gba`, route crt_record, shot f9500)
Pokes applied at f9490 (one frame before the shot), each a full route run:
- P2 `+0x16` lim (0x020108aa) 8 -> 32; P3 `+0x12` cap (0x020108a6) 2 -> 5; P4 put-y `+0xe` (0x020108a2) 37 -> 58.
All three f9500 frames are **byte-identical** to the un-poked scratch baseline (`shots_scratch/` vs
`shots_p2|p3|p4/`, PIL diff bbox `None` x3). The row is not read at f9500.
### Why the pokes are inert (dump + disasm evidence)
- Live row entry 0 `+0x1a` flags at f9500 = `0x00`: both blit bits (bit0 OAM, bit1 BG) are CONSUMED.
  The producer (`0x08028424`, sets `|= 0x13` at `0x08028532`) stages the row once at screen entry; the
  tilemap pass `0x08028758` consumes and clears the bits on that single draw frame. Later frames skip
  the row entirely - hence field pokes one frame before the shot cannot move anything.
- The tilemap pass is a pure dispatcher: per row, bit0 -> OAM blit (`0x08028798` `bl 0x4c7c`,
  `0x080287aa` `bl 0x503c`), clear bit0 (`0x080287e2`); bit1 -> BG blit `bl 0x561c` (`0x080287d6`)
  with args (staged buf, `{+0xc,+0xe}` as the coord pair), clear bit1 (`0x080287e4`). There is NO
  width-limit compare and NO second-line y arithmetic anywhere in `0x08028758` (full disasm in
  `work/gfx/p183/`, this session).
- The BG blit `0x0802561c` mirrors the SAME single put y into the puttab entry (`strh` x at +0x84
  `0x08025650`, `strb` y at +0x86 `0x08025658`) - one y per row in, one y per row out of the mirror.
  Its per-glyph layout loop (`0x080256b4`-`0x08025830`) synthesizes glyph positions from the ROM font
  metric tables (per-glyph attribute entry `idx*8`, width/offset tables at the `+0xe80`-offset pool,
  helpers `0x08027380`/`0x08027398`) - tables shared byte-identical with JP, NOT per-row stage fields.
- The cap/lim fields are not a clean function of the label string either: producer `0x080284a8`
  `bl 0x28a64` counts (double / single / all) over the measured string give `+0x12 = A+B+C`,
  `+0x16 = 4A+2B+C`; live values EN (2, 8) and JP (7, 28) solve to A=2,B=0,C=0 / A=7,B=0,C=0, which
  match NO count mode over the row strings (EN `Name ｱｱ` = 2 double + 5 single; JP `名前 ｱｱ` =
  4 double + 1 single). The wrap limit is therefore not a row field a stage TSV can edit.
### Conclusion
The wrapped glyph's line-2 y is placed by NO field or table entry in the structures the tilemap pass
consumes (row entry carries one y; puttab mirror carries the same one y); it is emergent arithmetic in
the BG blit loop over the shared ROM font tables, fixed at the single screen-entry draw frame. A
stage-TSV field edit cannot lift the EN label to one line; a fix would require a code cave into the
`0x0802561c` layout loop. Falsified per the assignment's stop clause: stopgap `N` stays shipped, the
undo to `Name` stays deferred, `text/script.tsv` 0x68418 untouched.
### Probe inventory kept (AGENTS.md: probes answer, never delete)
`work/gfx/p183/`: `scratchbuild.py`, `scratch_name.gba`, `pools.py`, `shots_scratch|shots_p2|p3|p4|
shots_en|shots_jp/`, `wram_scratch.bin`, `wram_scr6000.bin`, `wram_en.bin`, `wram_jp.bin`,
`crops/hdr_{sc,en,jp,p2,p3,p4}8x.png`.
