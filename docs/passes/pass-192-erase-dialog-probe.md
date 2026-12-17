## Pass 192 - erase dialog probe
2026-12-17: D1 (ERASE DATA confirm) / D2 (match intro line 2) / D3 (door exit dialog) settled-pass
collapse. Probe slice off pass-191 (`docs/passes/pass-191-erase-dialog.md`) and repro-189
(`docs/passes/repro-189-erase-dialog.md`). Cold routes on scratch `work/gfx/p191/scratch.gba`
(sha1 d76798357076ca9ea4495b5bcd16f9b25f2a0a3b, same as pass 191), WSL mGBA via
`tools/mgba_run.py`. Outcome: every shot cited below was vision-read by this slice; the
drawer/blitter seam named as the remaining hypothesis by pass 191 is **falsified with
evidence**, and a fifth settle writer (the map-record writer 0x08072628) is pinned. No fix
patch landed (geometry parameter not yet decoded); D1/D2/D3 stay ledgered open.
## Method
- Per-defect settled/typed shots: `work/gfx/p191/repro192/{D1,D2,D3}/` (3x crops), all
  vision-read this pass (verdicts quoted below).
- Stepper `work/gfx/p191/vram_step.py`, EXTENDED this pass: `core.memory.vram` exposes only
  0x18000 while the mGBA native VRAM image is 0x20000 with the BG maps at 0x18000+
  (`tools/mgba_run.py::region_bytes` docstring), so the previous map-blind windows missed the
  map rewrite. Windows now read the native buffer via `mgba._pylib.ffi`
  (`ffi.buffer(core._native.video.vram, 0x20000)`, slicing verified by `ffi_test.py`) and
  cover tile heads 0x180/0xF800/0x16500 plus map heads 0x18000/0x1A000/0x1C000/0x1E000.
- Disassembly: `work/gfx/p191/disasm_mapwriter.py` (capstone, WSL python3).
- Tile mosaics: `work/gfx/p191/render_tiles.py` (grayscale-by-nibble 4bpp tile strips),
  vision-read.
## Per-defect repro + vision verdicts (all shots read this pass)
### D1 - ERASE DATA confirm (route tools/routes/repro_erase.txt)
| frame | shot | vision verdict (this slice) |
|---|---|---|
| 5200 | repro192/D1/..._f005200_box3x.png | TYPED, clean: `Initializing the backup. The` / `dat`, crisp glyphs, no crush. Defect absent pre-settle. |
| 5400 | repro192/D1/..._f005400_box3x.png | SETTLED: L1 `Initializing` clean then crushed overlap where `the` belongs (glyphs fused into an illegible blob); L2 half-height crushed run, illegible; L3 `are you sure?` with `sure` double-drawn; Yes/No plate clean. |
| 6100 | repro192/D1/..._f006100_box3x.png | collapse persists, same signature; No plate clean. |
### D2 - match intro line 2 (route tools/routes/repro_dialog.txt)
| frame | shot | vision verdict |
|---|---|---|
| 17390 | repro192/D2/..._f017390_box3x.png | L1 settled near-clean: `Akari` cyan, `"Alright, I'll do my` / `best`, one stray vertical tick garble under `Alright`. |
| 18230 | repro192/D2/..._f018230_box3x.png | L2 typing frame ALREADY carries the collapse: L1 tail `+` garbled cell; L2 leading `ma +` fragment + half-height crushed run; L3 `re important:~` fragments. |
| 18400 | repro192/D2/..._f018400_box3x.png | settled, same signature as 18230 (crushed half-height L2 run + `re` leading fragment + `:~` tail garble). |
### D3 - door exit dialog (route work/gfx/p176diag/r4-derived; repro192 door shots)
| frame | shot | vision verdict |
|---|---|---|
| 9000 | repro192/D3/..._f009000_box3x.png | room scene + exit bubble, no dialog box; clean. |
| 9500 | repro192/D3/..._f009500_box3x.png | settled: L1 `The game is ending.` clean; L2 `Plea` clean then crushed half-height run; L3 `Return` clean then `to title` double-drawn/overlapped. |
| 10000 | repro192/D3/..._f010000_box3x.png | same signature persists. |
Common signature across all three: first chunk of each line clean, then a half-height crushed
overlap run, plus a later double-drawn word. D2 shows the collapse already on the L2 typing
frame - the settle re-render runs while/just-after line 2 types.
## Measurements
1. Data layer (carryover, pass 191): WRAM diff typed-frame vs settled-frame = ZERO bytes.
   Falsified.
2. VRAM settle-rewrite regions (pass 191): tile head 0x180, atlas 0xF800 (8x16 tiles, stride
   0x40), typed-tile region 0x15C00, glyph block 0x16500+, map content 0x18000+ of the native
   0x20000 image.
3. Tile mosaics (render_tiles.py, vision-read): `repro192/tiles_atlas5400.png` - glyph ink
   confined to the top ~8 px of each 8x16 atlas tile, lower band blank/fragmentary;
   `tiles_glyph5400.png` - two interleaved 8 px runs packed per 16 px tile in the 0x16500
   block; `tiles_typed5200.png` - typed region single-height runs. Consistent with the on-screen
   half-height crush: settled packs glyph rows at a wrong pitch while the map still reads 8x16
   tiles.
4. NEW - map-region writer (this pass): stepper with map windows, `--step-from 5326`, frame 5326:
   first change at step 22281 hits win 0x1E000, pc 0x08072664 / 0x08072660, lr 0x080727C1.
   Disasm: 8-byte record writer at 0x08072628 (row = (ptr-base)>>3 gated +r7>=5, attr OR
   0x4000|0x4F, row packed <<16; out-of-range branch stores raw r0/r1), stores at r4 = EWRAM
   0x02006000 stepping +8 per record; caller 0x080727BC inside routine 0x08072790; stack chain
   0x0800717F -> 0x080093DB -> 0x08005E1D -> 0x08072765. The VRAM 0x1E000 flip is a hardware
   copy of the EWRAM record block (the store at the event pc is to EWRAM; the window flip is
   observed on the same step boundary).
5. Settle tile writers (pass 191 stepper, reconfirmed): four low-ROM loops
   0x08005140-0x51B4 / 0x08002E90-0x2ED0 / 0x080037A0-0x37F0 / 0x08004280-0x42C0; at pc 0x37E8
   r3=0x40 vs r4=r5=0x20 (pitch mismatch candidate).
6. SEAM VERDICT (the pass-191 open question): the settled draw-call chain into shared drawer
   0x08026700-0x08026970 / blitter 0x08027324 is FALSIFIED. Every settle-frame VRAM write
   observed by the stepper (tile heads + map heads) originates in the four named tile loops or
   the 0x08072628 record-writer chain; the blitter hook never fired (pass 191 probe_blit.py);
   no settle writer pc lies in the drawer/blitter ranges. The re-layout writer
   0x08027E74-0x08027EF8 was A/B-proven inert (pass 191). The collapse is produced inside the
   settled re-render writers' geometry, not by the shared drawer.
## Verdicts + next move
- D1/D2/D3: same class, same source. Root cause narrowed (not yet fully decoded): settled
  re-render geometry - atlas/glyph pitch vs the map's 8x16 read (mosaic evidence + r3 0x40 vs
  r4/r5 0x20 at 0x37E8), plus the 0x08072628 record writer's row/attr packing feeding the map
  region. Data layer, re-layout writer, and drawer/blitter seam all falsified with evidence.
- Next move: parameter-level A/B of the settled vs typed pass inside 0x08072628 (row gate,
  0x4000|0x4F attr) and the 0x37A0/0x2E90 loops (pitch constants), via scratch cave patches
  (never build/); per-step shots + vision reads; only then a patches/ candidate (coordinator
  decides). D3 trigger remains unknown (repro-189: derived cold triggers inert).
- Probe scripts live in `work/gfx/p191/` (gitignored scratch): vram_step.py (extended this
  pass), render_tiles.py, disasm_mapwriter.py, ffi_test.py, probe_settle.py, probe_blit.py,
  surface.py, wp_probe.py, diff_dumps.py, flag_timeline.py; dumps erase_vramfull5200/5400.bin,
  erase_pal5400.bin; shots under repro192/.