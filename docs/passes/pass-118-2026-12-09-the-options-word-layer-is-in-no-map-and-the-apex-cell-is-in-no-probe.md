## Pass 118 (2026-12-09): the options word layer is in no map and the apex cell is in no probe

### Landed

- `tools/check.py`: pytest runs with `-n auto` when `xdist` is installed (gate wall clock
  drops to the slowest shard; the suite is 348 tests and was single-process).
- `tools/qa_shots.py`: the 21-screen battery's 42 cold mGBA runs go side by side through
  a `ThreadPoolExecutor` (min(8, cpu) workers; each shot is an independent cold run writing
  its own frame file), diffs stay per screen. Battery re-run green after the change.

### The apex hunt, closed as an open bug
Defect (user, several reports): the top row of the `A` in DATA and of the `A` in ERASE DATA
is missing on the options screen (`erase_data.ss0`, `messy_options.ss0`). `inkcheck` proved
the missing ink objectively in pass 117. This pass tried every remaining route to a fix and
each one died on measurement:

1. **Regenerate the words with a complete cell map** (`gfx_bandtext`): impossible - every
   cell map in circulation misses the apex cell. The pass-8 ink map was derived from the
   shipped EN ink, and the apex row was never stamped, so it is not in that map.
2. **Boot-probe sweep** (`tools/atlasmap.py 0x3C2040 0x3C2F80 --shot 5300`, 9 s, 93
   block→bbox rows): no box with y < 65 exists - the JP↔build diff has **zero ink in the
   top word rows**, so the sweep can never see the apex cell either. `atlasgrid` pins only
   40 of 93 origins and is marked untested; its partial TSV is a work artifact, not a map.
3. **Marker sweep on a scratch ROM** (0x3C2000-0x3C3000 painted, f5300 shot): the word band
   shows plate grey at the expected cell-grid rows and no full-width marker rows - the only
   colored rows (y54, y63, y66-69) do not match the marker pattern. `gfx_cellmap read`
   decodes 0 cells across all 32 palette blocks on that shot. The 0x3C2 atlas does not feed
   the on-screen word here (pass 117's decoy verdict, from the other side).
4. **VRAM reference scan on a fresh `vramfull` dump at f5300** (131072 B): the 21 staged
   word tiles are present (VRAM tiles 0x619-0x66C, bytes identical to the 0x3C2040-0x3C2F80
   region) but have **zero references from any BG map or OAM entry anywhere in the 128 KB**.
   The word layer is drawn from tiles nothing points at - the layer itself is still unknown.

Verdict: the clip ships as an OPEN BUG (status.md). The word is legible; the loss is the
2-3 px apex row of two A's in one menu. Next probes, cheapest first:

- trace the DMA/copy that fills the word's VRAM tiles at boot (the `dmawp`/`ramwp` tracer
- read the BG fetch windows per frame (sentinel boxes) to find the map base the PPU actually
  fetches the word from at f5300;
- finish `atlasgrid` (resolve the 53 straddling boxes from the grid phase) before trusting
  any of its output as a cell map.
### Release


v0.7.6: tooling + docs on top of v0.7.5; the ROM carries no stage change (pass 117 reverted
the only candidate fold, build byte-identical to v0.7.5).