## Pass 129 (2026-12-10): the RENAME e-arm restore and the predicate re-box

User's playtest of v0.7.8 came back with three options-plate defects: RENAME reads as
RENAMI, ERASE DATA's three A apexes are clipped, and a stray slash crosses R/A. This pass
fixed the first and re-pointed the gate at the other two.

1. **RENAMI was pass 128's over-clear.** Pass 128 zeroed row 3942404 to kill the tick, but
   that row also carries the last E's middle arm (y23, cols x112-117): the user's "I" was
   the tick *plus* the arm reading as a stem. Restored the row's pre-128 new bytes with one
   nibble cleared (plane0 row 7 col 7 = the tick px at x119): 8x vision on the routed shot
   shows a full E, no tick, no stray. The tick predicate's box had to move with it: the old
   box (112,23,16,9) counted the E's own arm tip as the tick, so it went red on a correct
   word; TICK_BOX is now (118,23,10,9), right of the arm, 0 px on the fixed build.
2. **The gap dither is gone but the stray slash is not.** Row 3942852 (block 0x3c29c0, the
   gap between R and A) holds only index 2/3 dither - no index-1 ink - so zeroing its new
   column is lossless for the word and removes a dither blob under the R/A gap (8x vision:
   the blob is gone, the slash is not). The slash therefore lives in another feeder row
   (candidates: 3942884 in the R block, 3942820 in the A1 block, 3943716 in the A1 top
   tile); attribution needs the causal tracer, not more decode-by-hand. Queued as pass 130.
3. **options_apex was blind.** Its two y56 boxes gated the legs' top row, which has ink
   whether or not the apex exists - it passed while users saw clipped apexes three times.
   Measured on the shot: A_d1/A_d2 top ink row = 56 (flat-top = clipped), A_er top = 53
   but only at cols 86-87 (right edge of the apex). APEX_CELLS is now the three apex rows
   (80/127/145, 53, 8x3) and the verdict demands ink in the centre columns x0+2..x0+5:
   red [0,0,0] on the current build, green once pass 130 writes the apex px.

Checks: `tools/check.py` 390 passed / 8 skipped; `tools/screencheck.py` on the rebuilt ROM:
options_apex red [0,0,0] (gates the real defect now), options_data_d green,
options_rename_tick green with the new box. Entry:
`docs/passes/pass-129-2026-12-10-the-rename-e-arm-restore-and-the-predicate-re-box.md`.