# Status

## Done
- Step 0 (repo setup): template, tools (skill.py, tbl/bps/romdiff), pre-commit hook (`core.hooksPath tools/hooks`), `rom.sha1` pinned (4 dumps), build.py + tests/test_text_patch.py identity test (base JP + `patches/hikago_v0.3_text.bps` == English v0.3 sha1), mesen (MesenQA AppImage + vendored dotnet 10.0.15), gba_bios, smoke boots the original ROM (KONAMI splash, frame 540).
- Recon head start: existing patch is open source — vendored to `docs/re/hikago/` (hikago.xml = all strings + pointer addresses; graphics/*.bmp = redrawn labels; menu.act).

## Next
- Phase 1 recon: boot the v0.3 build, survey remaining Japanese graphics (title, menus, banners, credits); locate tile/BG data for each in the ROM; check what hikago graphics/ already covers.
- Phase 2 debug tool: warp/menu shortcuts in Mesen Lua.

## Open bugs
(none)
