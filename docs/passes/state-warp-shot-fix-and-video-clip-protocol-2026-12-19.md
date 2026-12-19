## State-warp shot fix and video clip protocol (2026-12-19)

## The bug: --state with --shot replayed boot

`mgba_run.py` built `Session(a.rom, [])` and passed `--state` only to a validating
`core.load_raw_state()` before the run. `Session.run()` resets the core when shots exist
(it binds the software renderer at reset), which wipes that load, and re-warps only from
`self.state` - empty. Result: any `mgba_run --state S --shot N` printed "loaded state"
and then showed the KONAMI splash timeline. The ramdump round-trip test never took the
shot branch, so it stayed blind; `mgba_warp.py` passes the state positionally and was
never affected.

Fix: `Session(a.rom, [], a.state)`. Regression test `test_state_shot_matches_cold_frame`
(cold f601 shot vs warp f1 shot, pixel-equal) in `tests/test_mgba_state.py`; green under
WSL in 4.8 s. Bare pytest skips the emulator tests by design (bindings need the vendored
loader); the run recipe that makes them run:

    LD_PRELOAD=$PWD/tools/mgba-build/mgba-shim.so \
    PYTHONPATH=$PWD/tools/mgba-build/python/lib.linux-x86_64-cpython-314:$PWD/tools/shared/tools:$PWD/tools \
    python3 -X utf8 -m pytest tests/test_mgba_state.py -q

Consequence for old evidence: every `--state --shot` observation taken before this fix is
boot-era, not the frozen frame. Route-replay observations (`--route`) were unaffected.

## The state package

`work/accel/rec8_panel.ss0`: named save rec8 (Name row AAAA, Total 1W 0L 0D), frozen at
the panel-stable frame (f7600) of the truncated route `work/accel/rec7400.txt` (the
record_panel prefix up to the A tap + 900 idle). Warp-to-shot costs ~1.2 s against ~40 s
of route replay; the per-instruction trace window is the real slow part, and a warp lets
a trace start stepping at the panel frame instead of replaying the preamble.
`work/accel/tbl_f60.bin` = wram 0x02010838+0x130 (row table) at the panel frame.
States freeze RAM, not ROM: regenerate after any code, font or gfx edit.

## Video clip protocol (user directive: "the llm model can do video now")

`tools/vision_clip.py` stitches a `_fN.png` sequence into an H.264 mp4
(`tests/test_vision_clip.py`, 3 green: count, frame order, per-frame identity under
lossy codec; unnumbered frames rejected). Dense-shot recipe:
`mgba_run ... --shot "$(seq -s, A B C)" --shot-out DIR` then stitch at 20 fps.

Blocker measured, not assumed: `read`'s video ingest fails with "Media operations
require ffprobe" even after ffprobe is installed and visible on PATH in both the eval
kernel and a fresh shell (`shutil.which` finds it), and even under a fresh output name
(not a per-path cache). The media layer's lookup is broken in this harness build.
Until it is fixed, temporal verification falls back to a contact-sheet grid (one read,
N time samples across the window) or dense stills; clips stay in `work/qa/` so a later
harness fix can ingest them without re-running the emulator.

First clip and read: `work/qa/clip_rec.mp4` (record panel open, f6900-7590, 117 frames);
grid `work/qa/rec_grid.png` read: hub Archive marquee scrolls correct (f6990 mid-word),
open transition is a clean single wipe at f7020, panel static and garble-free after;
the only defect on screen is the static class-A fill-side cap (`N` + empty name cell +
`/Rank`), confirmed on a NAMED save at `work/accel/r1x/f007500_2x.png` (Total/Tsum rows
faithful: 1W 0L 0D, Comp. 3%) - cap is fill-side, not save-side.

## Dead ends recorded

- WSL/host ffmpeg: absent on both; imageio-ffmpeg bundles a writer-only ffmpeg, static-ffmpeg
  supplied the ffprobe that read still cannot see. No system-wide ffmpeg install was done.
- `read` of the mp4 under a fresh filename: same failure - rules out per-path result caching.