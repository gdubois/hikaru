## 2026-11-21 (pass 7, main session) — chrome-label hunt: method + wall documented
- New locator `tools/p6_zero_sweep.py` (zero a ROM window, re-run a screen, diff boxes,
  print count + bbox). Proven sensitive: 0x4FF600 -> 620 px, 0x4FF800 -> 491 px on the
  shipped archive buttons.
- Control that reframes everything: with `--state-in ui_options.mstate`, zeroing ROM
  0x0-0x4000 changes nothing on screen -> code/art are staged into RAM at boot and the
  savestate restores them. Every earlier negative result for the options/setup/multiplayer
  labels came from state-based runs and proves nothing. Next hunt must cold-boot.
- Setup screen sweep hits only 0x4E1D40/80, 0x4E1F40/80 = the yellow cursor ball
  (bbox 113,18-124,29) — no text source in 0x4E0000-0x520000 for that screen either.
- Mapped the `HG` container families (02 OBJ maps / 05 tile-index maps over a raw 4bpp
  chunky pool / 03 label-sized *compressed* bitmaps at 0x3225C0-0x325xxx) and the 5-word
  descriptor tables that pair a screen's chrome items (0x2CE310, 0x539920, code refs
  0x68588-0x689C0). Type-03 payloads are not raw pixels: need a codec before redraw.
- Exact-mask screenshot-vs-VRAM matching: written, tested, deleted — false negatives, the
  plate's own brightness breaks exact masks. Zero-sweep is the working locator.
- No ROM/text changes this pass; build and patch unchanged (`739bd194…`).

