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
