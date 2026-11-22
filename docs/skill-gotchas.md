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
