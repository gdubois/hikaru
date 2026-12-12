## Pass 137 (2026-12-11) - TilemapTrace investigation

## Summary
TilemapTrace subagent traced the options-screen BG1 tilemap writer and completed the investigation.

## Findings
- Confirmed the BG1 tilemap writer profile is identical base-vs-build (v0.3 doesn't shift the writer)
- Decoded the actual VRAM tilemap at f5300 and matched it to the ROM blob at `0x33D844-0x33E200`
- Found DATA-A1 apex pointing at tile 0 (blank) instead of tile 101 (the A glyph)
- The fix re-points the cell to tile 101 so both A's share DATA-A2's painted glyph

## Tools created
- `tools/gfx_tilemap_writer.py` - traces who writes to the BG1 tilemap using mGBA watchpoints
- `tools/gfx_tilemap_blob.py` - decodes tilemap blobs (with tests: `tests/test_gfx_tilemap_blob.py`, 5 tests passing)
- `docs/re/tilemap-writer.md` - documentation about the tilemap writer mechanism

## Outcome
Investigation complete. The defect was identified and the fix mechanism established. Pass 138 landed the actual fix.