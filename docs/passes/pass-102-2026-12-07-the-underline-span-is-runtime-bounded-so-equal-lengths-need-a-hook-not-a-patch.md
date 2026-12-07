## Pass 102 (2026-12-07): The underline span is runtime-bounded, so equal lengths need a hook not a patch

## The ask

docs/status.md Next item (6): the options-screen underlines ship at each bar's
physical maximum (RENAME 64 px, END 32 px, ERASE DATA 152 px) because the underline
cells only exist where JP drew ink. The user asked for all underlines the same length
as ERASE DATA. This pass is the RE pass that decides whether that is patchable.

## Verdict: hook-only - no TSV shipped

The bar length is bounded by the runtime blit's source->destination span, not a
ROM-resident cell count. Full mechanism + byte-level evidence in
`docs/re/underline-blit.md`. Summary:

- The live source is the **record at `0x083C2044`** (ROM-resident, 122 tiles x 32 B),
  proven by painting it and watching the bar change (pass 86/97, re-proven here). It
  has no direct pointer in the ROM and no `{pointer, count}` descriptor - the blit
  addresses it via a scene base + offset, and the width lives in code.
- Each bar is a **sub-tile row-window composite**, not a cell grid. RENAME's band row
  (y30-31) = rows 6-7 of record tiles 87-97 -> x56-143; its lower row (y32-34) =
  rows 0-2 of tiles 114-121 -> x64-127 (structural hole x80-87) plus rows 0-2 of
  tiles 108-113 -> x136-143 (plate gap x128-135). The widest cell any record tile
  reaches is **x143**; nothing feeds x144-207, so 152 px is unreachable by painting.
- The `0x0853F184` "record tile-offset table" named in status.md is **not** the bound:
  it holds a u16 tile-number run (0x18-0x28) that no ROM pointer references and that
  does not index the record's bar tiles. (status.md correction noted in the RE doc;
  the coordinator owns that file.)

## Probe

`tools/gfx_underline_probe.py` (kept): paints candidate extension tiles with the bar
pattern, shoots the options route cold on a scratch ROM, prints per-row colour spans +
diff bbox. Run on `work/gfx/p102/scratch.gba` (sha1 `4269b7e1...`, the build):

```
band y30  [(64,143)]                          <- caps at x143 (tiles 98/99 not sampled)
lower y32 [(64,79),(81,81),(84,127),(136,143)] <- extends to x143, gap x128-135 = plate
lower y33/y34 [(64,127),(136,143)]
END  y102-106 [(64,95)]   ERASE y66-70 [(56,207)]   <- controls, unchanged
diff bbox (80,29,144,56)  <- changes confined to the bar region
```

Shot: `work/gfx/p102/shots/underline_probe_gba_f005300.png`, zoom `zoom_rename_probe.png`.
The lower bar DID extend past x127 (to x143) by painting 108-113 - so the blit copies
sheet pixels across a span wider than the ink - but it stops at x143 and leaves a
structural gap, confirming a fixed runtime span rather than an extendable count.

## The hook (design only, not built)

If equal lengths are re-scoped: free-space trampoline at **`0x087FC790`** (the repo
cave, pass 68/98) intercepts the RENAME/END underline blit and widens the destination
to 19 cells (152 px, x56-207), filling procedurally with the 3-colour bar stack
(band rows 6-7 teal, lower rows 0-2 teal/blue/purple). ERASE DATA already ships 152 px.
No speculative patch is shipped: the record has no cells to extend.

## Notes

- The settled options shot shows **three** underlines, not four (a full-screen scan for
  the three bar colours finds only y30-34, y66-70, y102-106). The task's "all four" is
  a miscount; the verdict is unchanged either way.
- No pytest gate: the verdict is "not patchable," so there is no shipped-row invariant
  to assert. No `build.py` change and no stage TSV are needed.
- Nothing outside `tools/`, `docs/re/`, `docs/passes/`, `work/gfx/p102/` was touched.