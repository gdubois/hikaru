# Skill gotchas hit in this repo

- platform-gba / emulator-qa: `fetch_emu.py mesen` on Linux installs a framework-dependent .NET 10 single-file AppImage — no runtime bundled. Fix: `fetch`/extract dotnet-runtime-10.0.15-linux-x64.tar.gz into `tools/dotnet/`, `--appimage-extract` the AppImage, symlink `tools/mesen/Mesen.exe -> squashfs-root/AppRun` (emu.py only globs `Mesen.exe` on any OS), and set `DOTNET_ROOT=$PWD/tools/dotnet` for every emu.py run (the apphost copies into the run dir find the runtime only via env).
- emulator-qa: `bps.py apply` argument order is `ORIG PATCH OUT` (not PATCH ORIG OUT); passing them swapped gives a confusing "not a BPS patch" error.
- jp_left.py exits 1 when it finds Japanese (it is the "is this an issue?" signal, not an error); don't gate on rc when feeding its output to other tools.
- jp_left `+1` secondary pointers point mid-record: the 4-6B runs there (ペ機, ヂ喫, 麹高メ) are junk, not text — extract must skip records that fail SJIS decode, and truly-missed records like 投了しますか (0x67104, record contains SJIS-invalid bytes) get a manual TSV row.
- SJIS score templates store sample scores as full-width digit bytes (黒の地２４目): keep the full-width digit bytes at the same byte offsets when translating, since the engine patches those bytes at runtime.
- Upstream asset tables (hikago.xml) record offsets but **no tile codec**, and the
  codec is per asset. Settle it by byte-exact tile search from a known render
  (`tools/p9_codecfind.py`), not by decoding until it "looks right".
- Tile extraction from a flat pixel list must respect the image stride: `idx[o:o+64]`
  is only a tile when the image is 8 px wide. Slicing 64 flat px of a 64-wide render
  silently gave 2/54 matches for a block that is 49/49.
- platform-gba: OBJ art is DMA'd **whole cells**, so a tool that matches one 8x8 tile at a time over
  a limited ROM range reports "no ROM match" for art that is verbatim in the ROM. Match the cell
  (tile k at src+k*0x20) and pool the whole ROM — that is what turned "runtime text, not tile art"
  into named offsets for a setup-menu's titles (`tools/objmap.py --runs`).
- platform-gba: 4 bpp OBJ pixels address the palette bank's **upper half** (nibble n -> entry 16+n).
  Rendering a canvas that uses nibbles 8-15 as if it used 1-7 colours the art wrong; colour from the
  same frame's palette dump, and state which nibble range the family uses.
- platform-gba / emulator-qa: when a cell's DMA is verbatim, a whole-cell ROM match against the
  **patched** ROM in the same frame dump is the paint proof - the visible pixels are the ROM bytes;
  a screenshot only shows layout/palette regressions (`objmap.py --runs`, `gfx_blocksheet.py --pal --bank`).
- tooling: a catalogue tool that refuses a write while *any* row disagrees with the shipped stages
  deadlocks mid-slice - installing stage rows for new offsets and flipping the index rows that cover
  them have to land together (write both rows through the tool's own load/save, then check).
- platform-gba: OBJ attr0 shape bits and attr1 size bits select a **pair** (GBATEK `sprites.md`);
  decoding them as separate height/width logs every square cell too short - 16x16 read as 16x8 - and a
  paint row sized that way leaves kanji ink in the cell's lower half. objmap now carries the SIZES
  table, and `--runs` only matches when the whole WxH tile window is contiguous: that is the check.
- platform-gba: a multi-cell OBJ run that is stored right-to-left indexes blocks by **tiles**, so a
  4x2-tile cell takes tiles 0-7 and the next block must start at 8, not at the 2x2 pattern's 4. Two
  blocks sharing tile indices collide in the tile->canvas map silently - the paint lands scrambled with
  JP ink left in one cell, while whole-cell pixel extents still look plausible. The check is decoding
  the composited OBJ VRAM and comparing tiles 1:1 with the patched strip (here: VRAM 0x11D00 ==
  `0x4EB8D4`, 16/16 tiles by ink count).
- platform-gba: `mgba_run.py --dump palette:0:1024` used to write **1023** bytes - the shim's
  `memory.<region>.u8[0:]` stops one byte short of `region.size`. Fed to `gfx_blocksheet.py --pal`, a 4bpp sheet
  read one entry short and every colour shifted: the sheet still proved shape and blanking, but its hues are
  meaningless on OBJ canvases (pass 48 paid this and blamed the cart: "Hikaru's dumps are 1023 bytes, not
  1024"). Fixed 2026-11-25 - `region_bytes` slices `u8[0:region.size]`, proven 1024 bytes at f700 of
  `boot.txt`. Stop padding palette dumps: an odd length now means a broken caller, not a short DMA.
- emulator-qa: mGBA >= 0.11 quick saves (`.ss0`) are **PNG files**: a screenshot plus the state zlib-compressed in a custom `gbAs` chunk (SRAM in `gbAx`). `core.load_raw_state` rejects them with "is not an mGBA state for this ROM". Inflating `gbAs` gives exactly the 397312-byte v7 raw stream mgba 0.10 writes, so unwrap and hand it to `mgba_warp.py` (`tools/shared/tools/ss_png2raw.py`, `tools/shared/tools/tests/test_ss_png2raw.py`).
- emulator-qa: a **scratch** ROM carries one painter stage, so Japanese art from *another* stage
  inside that pass's shot is no evidence about the built image. Pass 49 chased "the ring centre is
  still Japanese" through two wrong hypotheses before comparing the built ROM (`build/…gba`) against
  a JP run of the **same route at the same frame numbers** - `objmap.py --runs` then named the live
  runs in one line, and both hypotheses died.
- tooling: a "the painter touched only its own bytes" check must compare changed runs against the
  **merged** union of declared stage spans: two records of one family can sit adjacent in the ROM
  (`0x4EB854+0x80` then `0x4EB8D4+0x200`), so a single changed run (`0x4EB8C8+0x12`) legitimately
  straddles their seam and a per-row containment test reports a false positive
  (`tools/gfx_stagescan.py diff`).
- emulator-qa: **a savestate warp cannot prove where ROM art comes from.** Loading a state restores
  VRAM/OAM/SRAM as they were - the DMA already ran. `0xff`-filling the two candidate source windows for the
  free-play side panel and warping the panel's state moved **0 pixels** (`work/qa/p52sent/`), while
  `ss_obj.py` happily listed ROM runs for the same tiles: it matches the state's tile bytes against the ROM
  you pass, which is a byte match, not causality. Prove a ROM source with a cold boot plus
  `mgba_sweep.py` zero-window bbox diffs; use states only as lookers for what is on screen.
- emulator-qa: mGBA watchpoint ranges are **24-bit**, so IWRAM `0x03007C2C` must be watched as
  `007C2C` - `7C2C` silently matches nothing (pass 54 lost a round of "no hits" to this before reading the
  masked GPRs the probe prints).
- graphics: **a bright-pixel mask counts plate gloss as kana.** The link dialog plate carries a white
  sheen band at screen rows 48-56 (grey, R~G~B), so a luminance test (`lum > 700`) pulls a JP line's
  x-extent about 17 px left and every centred line comes out off-centre. Measure kana with `B-R > 40`
  and painted English ink with `B > 200 and B-R > 15` - `tools/shared/tools/gfx_inklines.py` does both (pass 63b).
- tooling: **quote catalogue notes single-quoted.** `tools/textindex.py --found ID --notes "..."` inside double quotes lets the
  shell command-substitute backticks in the note text; the row is recorded (exit 0) with the substituted
  words silently deleted, so the TSV loses the fact you were writing (pass 64 lost "dead" from a row note).
- tooling: **a `--poke` that masks its offset writes the wrong byte.** `vramtilewatch.py` used its own
  poke with `ad & 0x1FFFF` / `ad & 0xFFFF`, so an EWRAM write at or above `0x02020000` (e.g. a warp word
  at `0x0202A9A8`) wrapped into low RAM: no error, no complaint, wrong address. Fixed 2026-11-26 by taking
  the shared package's `poke`/`parse_pokes` (`tools/shared/tools/mgba_env.py`) - and note `ramwp.py`
  deliberately keeps its own poke, because its SEG list reaches SRAM/VRAM, which the seam does not:
  `docs/re/graphics.md`'s banner negative result was taken with `--poke-each 30000:0x0E000281:1:1`, an SRAM
  write (pass 65).
- script-engine: **a RAM field the script reads can be a per-frame mirror of an engine object**, and an
  op that looks like a setter can be a **wait** - the name-entry `F8010004 v` is "wait until mirrored field
  == v" (pass 68 read it as a mode store and called the unsatisfiable wait an interpreter hang). Name the
  writer with `ramwp.py --type change` and disassemble the handler before naming an op (pass 70).
- emulator-qa: `mgba_run.py --dump REGION:start:len=out` has **no frame selector** (every dump fires at run
  end) - use `--ramdump FRAME:REGION=out` or `ramwp.py --dump FRAME:ADDR:LEN`. And `ramwp --range A:L`
  defaults to one watchpoint per 0x200: a word watchpoint at `A` can miss a byte store at `A+1`, so a
  narrow "no hits" proves nothing (pass 70).
- (platform-gba) Some screen furniture is engine-drawn, not ROM tile data: after zeroing sweeps
  across every plausible ROM range come back clean, stop sweeping - the outlines/plates are composed
  at draw time and no tile edit will remove them (pass 71, name-entry panel outlines).
- (platform-gba) HG-composed objects anchor their art from the *body record*, not the blob header:
  repointing a body's art operand at another blob draws it at the wrong position, and the blob's own
  position bytes do nothing (pass 71 cand6/7). Art swaps need the body record, not the blob.
- (platform-gba) A label glyph can be double-drawn (same tile feeding two screen rows 4px apart);
  tile-space lettering then ghosts twice. Detect via sweep bboxes spanning 2 cells; if so, lettering
  in place is impossible - only an art swap works (pass 71, 決定 confirm key).
- (release) When your patch is built ON TOP of an upstream fan patch, publish a second BPS whose base
  is (JP + upstream patch), not the JP ROM: the addendum carries only your bytes and never
  redistributes upstream's text (game-1 pass 71: 69 KB addendum vs 220 KB full patch).
- (platform-gba) Tile-atlased label art can be staged as a VERBATIM ROM copy into VRAM and
  runtime-blitted at sub-tile (non-8-aligned) offsets: BG-tilemap decoding and 64-px palette
  pinning then find nothing, and zero-window sweeps give partial bboxes whose snapped origins
  are off by up to 7 px - treat sweep origins as selection hints only (game-1 pass 72, options band).
- (emulator-qa) mGBA screenshots expand GBA 5-bit palettes as (v5*255+16)>>5 (top-bit replicate);
  re-expanding with *255//31 misses every colour - compare 5-bit to 5-bit when matching tile
  indices to screen pixels (pass 72).
- (gfx-tools) A painter that crops a tile from the screen canvas by (origin+row/col) silently
  rewrites NOTHING if you pass dummy tile origins (OFF:0:0): every lookup lands outside the box
  and keeps the source byte. Pass true screen origins or select tiles from the map file (pass 72).
- (emulator-qa) A wrapper that rewrites `sys.argv` and then imports an mgba_env tool re-execs
  with the REWRITTEN argv (ensure_env replays sys.argv) - the tool re-runs the wrapper with the
  callee-style arguments and dies in argparse. Pass argv to the callee instead (`main(argv=None)`
  -> `parse_args(argv[1:])`; parse_args does not skip a prog name) (pass 73).
- (platform-gba) A run of 0x08-prefixed values right after a function is often that function's
  literal pool, not a text pointer table - text tables extracted from it make every consumer
  repoint strings the engine actually copies FIXED-LENGTH (ldm/stm) through the pool; a repointed
  string then renders as junk (`ts` for `Tsum.`, pass 74). Confirm with disasm before trusting a
  pointer column; ship in-place inside the slot's real headroom (distance to the next slot).
- (platform-gba) Label+value segments in fixed menu panels clip at the JP layout's width: a
  label one glyph longer than JP silently drops the value's trailing glyph (`0%` -> `0`).
  Count glyphs against the JP label, not the ROM slot bytes (pass 74).
- (platform-gba) A zeroing-window sweep maps one tile per window only when it steps on the
  container's block grid (record header + 16, stride = block size): a window `0x14` off that grid
  straddles two tiles, lights a half in two cells, and fakes "double-drawn" art - which then gets
  recorded as an engine-side art swap requirement. Check the grid against the record before
  believing any sweep's ghosting (pass 71 shipped half-blanked plate drops that way; pass 75
  re-derived `0x3E9054 + 0x20k` for the HG-04 row art).
  The sibling 8bpp chrome grid is 0x40 blocks (`sentinel.py --step 0x40`); 0x20 windows there blank half
  of each block. And check *sharing* before blanking an "empty" cell: one chrome block painted 64 px of
  the button row across x104-240, shared with the kept confirm cell, so the dead cells' dividers could
  not be dropped at all - pass 76 deleted that half of the stage instead.
- Dispatch hazard, learned the hard way: `task` returned two job ids whose agents never registered -
  no transcript, no result, ~40 minutes lost. Confirm every dispatch with `read proc://` before
  relying on it.
- History-sweep gotchas paid for during the 2026-11-25 purge: `git rev-list --all` also walks fetched
  remote-tracking refs, so verify a rewrite against `refs/heads/main` only; `filter-repo` silently
  removes the `origin` remote; `xargs -P` over `git ls-tree` interleaves output into garbage paths -
  dump serially.
- Smoke on native Windows cannot launch the Mesen AppImage (WinError 216), and the vendored mGBA
  bindings are `lib.linux-x86_64-cpython-314` only, so `import mgba` dies natively too: the whole
  emulator stack (`tools/smoke.py`, `tools/qa_shots.py` battery, `tools/mgba_run.py` shots) runs
  through WSL Ubuntu (`wsl.exe -e python3 ...`); probe kept at `work/probe_mgba.py`.
- `build.py` takes `--scratch PATH` (or `--scratch=PATH`) since 16058fc: `resolve_out(argv)` redirects
  OUT, a bare trailing `--scratch` with no path errors out, and an unknown flag is still ignored
  silently. History of the trap this replaced: before the flag, OUT was hardcoded and a verbatim run
  of the AGENTS.md scratch-ROM line overwrote the canonical `build/` image mid-wave (pass 173,
  2026-12-15 20:31Z; build/ is gitignored, the pre-fix image was unrecoverable). Interim workaround
  while the flag was missing: prove on a replica pipeline that writes only `work/gfx/pNNN/scratch.gba`
  (same stage order read out of build.py), or from a detached clean worktree with the untracked
  inputs (`rom/`, `patches/hikago_v0.3_text.bps`) copied in. The coordinator rebuilds + re-batteries
  `build/` at integration; a subagent never invokes build.py plain.
- `tools/shared/tools/ramwp.py` mGBA write-watchpoints false-negative in this environment: its own
  documented example address (0x02008788) reports 0 hits over a busy window, and the live dialog
  slot buffer 0x0200E154 - proven written by an EWRAM dump - also reports 0 hits over f8000-f9800
  (write and rw). Treat a zero-hit ramwp run as uninformative, not as evidence; pin writers by
  EWRAM dump-diff plus static disasm instead (pass-177).
- `hikaru/build.py` has no argument validation: an unknown flag (e.g. `--help`) is silently
  ignored and the script runs a FULL build, writing `build/` (2026-12-16, pass-179). Read the
  flag list in the source before invoking it with anything untested.
- (emulator-qa) `mgba_run.py` under WSL takes a route **file path** (`tools/routes/freeplay.txt`),
  not a bare route name; a name silently resolves to nothing and the run boots past the window
  (pass 180). keystone SRC for a hook builder must define **every** label it references - one
  missing label aborts assembly with KS_ERR_ASM_SYMBOL_MISSING after partial emit, so diff the
  label set against the SRC text before trusting a blob.
- (platform-gba) After any trampoline layout change, recompute the capstone gate indices in
  `tests/test_gfx_beg_oam_hook.py`: a skip-block-first layout shifts **every** index, and a test
  that still reads the old offsets validates the wrong instructions while passing (pass 180).
- (platform-gba) A hand-emitted thumb hook blob can drift from its own spec silently: the pass-179
  ring blob shipped `str r1,[r4,#0x20]` instead of `[r4,#4]` and `add sp,#0x18; pop {pc}` epilogues
  (pop the caller's stack word, not the saved LR) while the builder's spec said otherwise - the
  chained proof then regressed the beginner page full-frame and two unrelated routes shared one
  shot md5 (garbage PC). Before trusting any hook blob: capstone-disasm it and check push/pop
  balance, every store offset, and every `bl`/branch target against the design doc (pass 180,
  Main trace 2026-12-16).
- (platform-gba) A hook audit that disassembles one stage tsv in isolation invents phantom
  dead-pad branches: a row's new word can be another row's old anchor (beg_oam_hook row 24088
  emits `6cf02cfc` = bl dead pad, ring_oam_hook row 24088 folds it to `6cf072fc` = bl ring gate
  in apply order), so fold old->new across every stage tsv in apply order - and read the tsv
  header, which carries the chain - before judging any branch target (pass 180, Main trace
  2026-12-16; the shipped build word at 0x5e18 was correct all along).
- `tools/shared/tools/blockcopy.py` writes the WHOLE src ROM over dst (then copies the listed
  ranges src->dst); it is not an in-place range patch of dst. Piping "build rom -> proof rom"
  through it silently replaces the proof ROM with the build rom. Patch rows in place from the
  stage TSV instead. (pass-179, 2026-12-16)
- A code-hook proof ROM whose MISS chain `bl`s into a slot the sibling hook has not landed in
  yet renders every route frame black (PC into zeros). Build proof ROMs with the builder's
  `--proof-stub` (writes a stub `bl` at the MISS entry) until the sibling's tsv lands.
  (pass-179, 2026-12-16)
- `tools/bgmap.py --band` takes `x0,y0,w,h` comma-separated, not a range like `28-76`; and a
- JP-vs-EN `bgmap` run over the same route/frame is the cheap way to prove a garble defect is
- NOT in the tilemap slot layout: identical tile-index rows on both ROMs move the hunt to the
- char-block pattern mapping (font atlas stage) instead. (pass-180, 2026-12-16)
