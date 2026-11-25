## 2026-11-22 (pass 11, main session + Hg03Codec) — label atlas cracked, banner codec cracked
- **The pass-9/pass-10 blocker was an addressing artifact.** With correct hardware
  addressing (DISPCNT `0x1740` bit 6 -> **BG2 is 8bpp**, char block `0x4000`, 64-byte
  tiles, map `0xF000`) the name-entry labels are **verbatim 64-byte ROM copies**: 254/378
  BG2 tiles raw in ROM, label text rows (map rows 5-7, 10-12) in contiguous runs
  `0x351874`-`0x3E6234`. The 40 non-verbatim tiles (VRAM `0xE800`-`0xF4FF`) are a 60-of-64
  DMA stride (40 jobs at f4568 copy 60 bytes from `0x33FF14` into 64-byte slots), verified
  40/40 against the f6340 dump; 7 tiles at `0xE000`-`0xE1FF` are RAM memset padding
  (loop at `0x08007468`), no compression anywhere. Cell map `work/qa/codec/labelmap.tsv`,
  render `work/qa/codec/labeltiles.png`, write-up `work/qa/codec/FINDINGS.md`. Pass-10's
  "label pixels unaccounted for" (§Colours are not pixels above) is superseded.
  Caveat: offsets are `rom.find` first-hit; confirm by diffing a repaint.
- **Rank-up banner** (hikago.xml `rankup1`/`rankup2`) = `0x4FFF04` (64x64) + `0x4FFB04`
  (32x64) stored as **chunky 4bpp** 8x8 tiles (tile order row-major), not the GBA-planar
  default: 69/69 non-blank tiles verbatim under chunky vs 2-5 under every planar variant
  (`tools/p9_codecfind.py`, proof table in `docs/re/graphics.md`). The XML records no codec
  and the game converts chunky->planar on load, which is why planar renders looked like
  garbage and why I wrongly distrusted the offsets for two passes.
- New tools: `tools/p8_rankup.py` (locate/preview/`--apply` repaint of the banner:
  outline kept, interior ink erased, lettering centred on the bubble *body* not the tail,
  sparks over the three SFX marks), `tools/p9_codecfind.py` (byte-exact codec
  identification), `tools/hg03_dma.py` (Hg03Codec), `tools/upstream_gfx.py`, routes
  `archive.txt`, `freeplay.txt`.
- Repaint renders correct at preview level (`work/qa/rankup_en7.png`: `RANK / UP!` plus
  three sparks). **Not yet applied to the gfx manifest, not built, not smoke-tested.**
- Remote moved: `origin` -> private `https://github.com/gdubois/hikaru` (created this
  session), template kept as remote `template`.
- Banner repaint **applied and verified in the build** (`patches/gfx_labels.tsv` rows
  `0x4FFF04` 2048 B + `0x4FFB04` 1024 B, equal-size so no drift assert). Proof chain:
  diff old vs new build = 219 runs / 543 B, every byte inside `0x4FFB04`-`0x500704`;
  re-reading the built block through `p8_rankup` renders `RANK / UP!` + three sparks
  (`work/qa/rk_built.png`); `emu.py --smoke` ok on the new build
  (`sha1 9f456f16c2529baf919bb35fe988fd6a7e6a6d2c`).
- Uniqueness proof that this block *is* the loaded asset: all 64 distinctive
  (>=3 colours) tiles occur at aligned (`mod 32 == 0`) offsets only inside
  `0x4FFB04`-`0x500704`; the 7 other matches are misaligned shifted reads. No absolute
  or relative pointer to either offset exists in the ROM, so upstream derived them -
  the tile-identity + alignment test is what pins them.
- Not verified: in-game appearance of the rank-up banner. No route or warp reaches it
  (it needs a grading-game rank-up), and `tools/debug/warp.lua` named in AGENTS.md does
  not exist. Filed as issue #1; AGENTS.md corrected to name the real route tool.
- Repo plumbing fixed: the clone was **shallow** (pushes to a new remote failed with
  `index-pack failed`) and `docs/re/hikago` was a **phantom gitlink** (mode 160000, no
  `.git`, no `.gitmodules`) so `hikago.xml` and the 31 upstream RE files were untracked
  and missing from every push. Unshallowed from `template`, vendored the RE files as
  normal content, pushed `main` to private `github.com/gdubois/hikaru`.

