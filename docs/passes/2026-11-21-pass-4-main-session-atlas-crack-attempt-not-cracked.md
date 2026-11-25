## 2026-11-21 (pass 4, main session) — atlas crack attempt, NOT cracked
- Re-ran true-options probe (opt3 dump, f5300, DISPCNT=0040/BG2CNT=0083) + WRAM staging dump
  at f5300 (work/qa/wram_probe/ram.bin). VRAM 0xC000 (descriptor base, 4480 B) renders as
  gradients/streaks in 4bpp — NOT legible glyphs; VRAM 0xE000 = u16 pattern, NOT a tilemap;
  WRAM has no glyph bitmaps. Descriptor decode: "HG" | 4 | 70 | 4 | 0xc000 | 0x1180.
- Best remaining lever: static RE of blitter code at 0x3C1E00 (Ghidra/ARM). Full details in
  docs/re/graphics.md §Atlas crack attempt.
- Phase 6 graphics remains blocked on the glyph source — re-dispatch a worker with the
  graphics.md findings, or do static RE of 0x3C1E00 first.

