# Skill gotchas hit in this repo

- platform-gba / emulator-qa: `fetch_emu.py mesen` on Linux installs a framework-dependent .NET 10 single-file AppImage — no runtime bundled. Fix: `fetch`/extract dotnet-runtime-10.0.15-linux-x64.tar.gz into `tools/dotnet/`, `--appimage-extract` the AppImage, symlink `tools/mesen/Mesen.exe -> squashfs-root/AppRun` (emu.py only globs `Mesen.exe` on any OS), and set `DOTNET_ROOT=$PWD/tools/dotnet` for every emu.py run (the apphost copies into the run dir find the runtime only via env).
- emulator-qa: `bps.py apply` argument order is `ORIG PATCH OUT` (not PATCH ORIG OUT); passing them swapped gives a confusing "not a BPS patch" error.
