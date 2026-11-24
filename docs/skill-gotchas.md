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
- platform-gba: `mgba_run.py --dump palette` writes what the game DMA'd, and Hikaru's dumps are 1023
  bytes, not 1024. Fed to `gfx_blocksheet.py --pal`, a 4bpp sheet then reads one entry short and every
  colour is shifted - the sheet still proves shape and blanking, but its hues are meaningless on OBJ
  canvases. Pad the dump to 1024 or read colour off the screenshot.
