## Pass 34 (2026-11-24): archive title contrast - the colour path is measured, the wall was a probe artifact
- `tools/regscan.py` now also clears **one DISPCNT enable bit** per probe (`DISPCNT!BG0`,
  `DISPCNT!OBJ` rows) instead of only zeroing whole registers. At f9500 on the JP base: killing
  BG0 changes 17,355 px in box (0,72)-(239,159) - BG0 is the plate; killing OBJ changes 5,505 px
  in (13,8)-(228,134) - OBJ is the labels; BG1/BG2/BG3 change nothing (0 px). DISPCNT reads
  0x1140 via `io.u16[0]` and 0x1540 via the bus view: bit 8 BG0, bit 12 OBJ, bit 10 BG2 (bus view
  only, paints nothing), plus bit 6, unused on GBA. Pass 33's DISPCNT list above is wrong;
  GBATEK is right (8-11 BG0-3 enable, 12 OBJ, 13 text windows, 14 OBJ effects, 15 BG3 effects /
  modes 5-6 BG2 16bpp), and `bgmap.py` + `ppu_regs.py` now print those maps - the mid-session
  change of bgmap's enable decode to bits 0-3 was itself the bug and is reverted (its
  `mode & 7` is now `& 3`).
- `tools/objmap.py` over `--dump vramfull` + `oam` + `palette` at f9500: the two labels are
  `obj#2 box(88,8) 32x16 <- 0x4FED74` and `obj#1 box(120,8) 32x16 <- 0x4FEC74`, both
  `4bpp pal0 prio3` - plain **OBJ palette bank 0**, no blend, no 16bpp, no special bank. Bank 0
  (5-5-5 RGB, from the f9500 palette dump): 0 transparent, 1 (139,139,139), 2 (197,197,197),
  3 (255,255,255), 4 and 10 (139,41,57), 5 (197,41,65), 6 and 11 (255,49,65), 7 (49,139,139),
  8 (65,197,197), 9 (98,255,255), 12 (65,106,164), 13 (0,180,238), 14 (98,98,98), 15 (205,205,205).
- Nibble histograms of both runs, JP vs build: JP uses {8,9,10,11,12,13,14,15} over index 0 - the
  JP RECORDS title is a cyan/red/grey gradient, not one ink. The EN stage uses **index 7 only**
  (49,139,139, luminance 112) over transparent 0, on a backdrop of mean luminance 191 (sampled
  from the f9500 shot). One mid-tone with no keyline: that is the entire "washed" bug.
- Pass 33's "filling every tile with each of the 16 indices paints the plate colour (16/16)"
  proves nothing: filling every tile paints the whole 32x16 object box in that value, so it
  measured the plate, not ink contrast. The "JP art is holes in an OBJ plate" model is dead -
  index 0 is transparent over a light panel and dark bank entries (4/10, 12, 14) do exist.
- Fix queued, no unknowns: repaint the two runs in JP's index language (ink 10 or 12, keyline
  15 or 3, background 0) from the unstaged image (`tools/gfx_unstage.py` -> `tools/gfx_labels.py`),
  rebuild, confirm with `mgba_run.py --route tools/routes/crt_record.txt --frame 9500
  --shot 9500`. Comparison dumps: `work/gfx/p33/{f9500,en9500}_{v,o,p}.bin`; renders
  `work/gfx/p33/{jp,en}_obj_objs2x.png`.

