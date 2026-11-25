## Playtest build handed to the user (2026-11-24)
- `build/Hikaru no Go (English).gba` sha1 `a77cfa31bbd8ad22affbae1e54b8196c53f99298`, rebuilt from HEAD `0177299316`
  byte-identical to the ROM the 18-screen battery and `emu.py --smoke` were run against.
- `dist/hikago_english_incomplete.bps` (gitignored) 196684 bytes, sha1 `72a5b45be78ab694ad4032a07f4e4727439f4b67`:
  `tools/bps.py make` self-verifies, and applying it to the base JP dump gives back the same sha1 as `build/`
  (base crc32 `5A6C7537`, result crc32 `3E3D184A`). Base must be `rom/Hikaru no Go (Japan).gba`
  sha1 `a96299f55026b959ed806bff0fb4a440d33e65af` - not the Rev 1 dump.


