## Savestate bridge + two new surfaces mapped (coordinator, 2026-11-24)
- User ruling (decisions.md 26): **keep** the ring ink family (body 15 / edge 8 - purple body, cyan
  rim) and re-letter every drawn word in the same cap family and size, **including the six already
  Latin `ON`/`OFF` canvases** pass 47 left as drawn ("the look is jarring, redraw them like the rest").
- The user dropped two mGBA quick saves in `save_states/` (gitignored): `freeplay_setup.ss0` (the
  free-play match pad) and `freeplay_side.ss0` (a live free-play game, side panel visible). They are
  **PNGs** in mGBA >= 0.11, so the repo's bindings rejected them. Bridge: `tools/ss_png2raw.py`
  (+ `tests/test_ss_png2raw.py`, 4 tests) and `tools/ss_obj.py` - warp a GUI state and print
  `objmap.py --runs` for that frame. Gotcha line in `docs/skill-gotchas.md`.
- New surface, the **in-match side panel** (free-play): the kana are 8x8 OBJs, OBJ palette 3, tiles
  `0x2C0`-`0x2D3` at boxes (193,71)…(225,148), sourced from ROM `0x6E8DC`-`0x717DC`. Duplicates:
  `0x6E8DC` twice, `0x6EB9C` four times, `0x6ECBC`+`0x70BFC`+`0x717DC`, `0x6EAFC`+`0x70A3C`+`0x715FC`,
  `0x6EFFC`+`0x6D094`; **six tiles report no contiguous ROM run** (deduped/composited), so this art has
  to be lettered tile-by-tile, not as one `0x80` block. On screen: `アタマハ` and `モワス` per player,
  a big `OFF`, and the second name plate holding JP `あ` (engine text via the v0.3 tables, not art).
  Dumps + shot: `work/qa/p52/`. This one is real: all 14 source runs read **byte-identical between the JP
  base and the verified build** (unpainted), unlike the FX canvas above.
- The free-play ring's left glyph (`F` + a star, screen (7,56)-(40,84)) is **not** an open surface: its
  run `0x4EAABC` is the canvas index row `gfx.link.fx` (演出 -> FX) already paints. The crop that read
  identical on JP and the build came from the user's *savestate*, and a state carries the VRAM of the
  build it was saved on. Warping that same state onto the verified build (`tools/ss_obj.py
  "build/…" save_states/freeplay_setup.ss0 --frame 300`) renders `FX ON` in the cap family
  (`work/qa/p53/setup_cmp.png`), and `0x7F0DC8` is not a byte-identical twin (first bytes differ).
  Same failure mode as pass 49's PadCentre claim: **a state shot is a looker, never proof.** Dumps:
  `work/qa/p53/`.
- Queued, in order: pass 51 `OnOffStyle` (re-letter the six ON/OFF canvases; `tools/gfx_begpage.py` and
  `tools/gfx_matchlabels.py` - **dispatched**, after PadCentre landed), pass 52 `SidePanel` (the
  tile-by-tile kana above, new stage + new battery screen; the battery's `freeplay` frames hide the kana
  behind the Sai tutorial chibi, so it needs a route that clears the tutorial), then the link-plate
  atlas (`gfx.linkmsg`, `gfx.linkname.plate`).

