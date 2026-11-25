## Passes 56+58 integrated (coordinator, 2026-11-25)

- `build.py`'s stage list is now a `GFX_STAGES` tuple and `tools/audit.py` reads that tuple out of
  `build.py` instead of keeping its own copy: the copy was already blind to both new stages, which
  is why the byte audit reported 421 undeclared writes the moment the stages were built. One line
  in `build.py` now covers build and audit.
- Build: `build/Hikaru no Go (English).gba` sha1 `2922bc1380de…2bf7ac7c`, free area `0x7fc78b`.
  `tools/audit.py`: 3616 text rows, 777 gfx runs, 7714 changed ranges, **findings 0**.
  `tools/check.py`: 114 passed, 1 skipped.
- Battery (`tools/qa_shots.py`, now 19 screens — `freeplay_panel` added, route
  `tools/routes/freeplay_side.txt` f41000, because none of the 18 existing screens shows the
  panel): SAME for boot, archive, title, modes, hub; DIFF name_entry 2436 px, name_warn 2173,
  options 2457, crt_record 5392, record_games 5392, record_details 5392, match_setup 10230,
  multiplayer 10090, freeplay 2027, match_tabs 4013, komi_values 9338, hcap_values 9350,
  beginner_page 9962, freeplay_panel 710.
- Shipped-build proof of the panel lettering: `work/gfx/p58/shipped_pair.png` — JP
  `藤嶋あかり / アゲハマ` against EN `Akari / PRISONERS`.
- Smoke: `emu.py --smoke` ok (final frame has content). BPS:
  `dist/hikago_en_gfx_2922bc13.bps`, 201037 B, self-verified (base crc32 `5A6C7537`, result
  `5042B8B4`). Not published, per the standing rule.

