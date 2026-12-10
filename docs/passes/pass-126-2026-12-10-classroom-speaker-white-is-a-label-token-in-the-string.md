## Pass 126 (2026-12-10): classroom speaker white is a label token in the string

The pass-124 residual - the tutorial classroom's speaker name rendering white while the
salon's renders yellow - is closed. It was never a palette problem: the per-span colour
index the residual asked for lives in the conversation string itself.

Mechanism (measured, not inferred): the renderer parses a leading `Ⅲ<Name` token off each
dialog line into a label span painted with the scene accent (dialog-bank entry 9, `0x03FF`
after pass 124). The v0.3 EN pass deleted the spaces around the `Ⅰ`/`"` punctuation on 115
wrapped classroom lines, fusing the label token with the body quote; the parser fell back
to the body entry (3, white) for the name. Proof of the flip: `build/hikaru_white_3.ss0`
state + A-march at f12600 renders the "To beginners" line (one of the 115) - unpatched
build label white (0 accent px in box (6,108,40,15)), patched label accent (205 px, cyan
under the lesson-panel override bank at that frame; the same token renders yellow in a
raw-bank context - `hikaru_white.ss0` march f1200). A negative probe that killed the
attribution loop: poking dialog-bank entry 9 mid-march cannot turn a fused label yellow -
the label span never reads entry 9 when the token is malformed, and a same-frame string
swap is the only thing that flips it (scratch A/B, same state, same march).

The user's capture-moment white (`--state`, zero presses) also persists on the patched
ROM: the state freezes the *parsed* span buffer, so only a fresh parse (any A-press
march) picks up the token. State-warp semantics, documented in graphics.md, not a fix
failure.

Fix: `text/script.tsv` +115 rows - token re-split (`ⅢHikaruⅠ "` form matching the 913
already-wrapped lines), over-long strings relocated to free space, line records repointed;
`build.py`'s `tools/text2.py insert` applies them. No code, no trampoline.

First commit-point ping came back NO-GO from `tools/audit.py`: 16 of the 115 rows carried
over-large max_len (59/71-style), so text2 wrote them in-place and the NUL pad ate the
next record - the audit docstring's exact corruption class. Fix: max_len =
min(gap-to-next-record, len(cp932 en)) on all 115 rows, which forces relocation for every
one and keeps the declared spans disjoint; re-verified with a fresh `text2.py insert`,
a tsv-level span scan (0 overlaps) and the predicate.

Gate: `tools/screencheck.py` gains `classroom_speaker_colored` - state-derived
(`work/qa/states/hw3_y.ss`, from `build/hikaru_white_3.ss0` via `tools/sspal.py` + the
pass-124 bank patch), route `tools/routes/classroom_speaker.txt` (A-march), f12600, name
box (6,108,40,15), accent (cyan or yellow) px >= 100. Verified on scratch ROMs: PASS on
the patched (205 px), FAIL on the unpatched (0 px). SKIPs cleanly without the state
(gitignored). Synthetic red/green tests in `tests/test_screencheck.py`.

Also touched: `docs/re/graphics.md` "Speaker-name accent" gained the pass-126 resolution
section; `docs/text-index.tsv` row `gfx.dlgname.labelspans`; `tools/screencheck.py`
docstring's stale "classroom keeps its white" note corrected; `shoot()`/`main()` now
support state-carrying predicates.

Probe archive (gitignored, reproducible): `work/gfx/p126/` - scratch/scratch2/scratch4
patched ROMs, hw1_y/hw2_y/hw3_y states, warpA-warpZ2 march shot sets, `pal*.bin` palette
dumps, `march1/2/3.txt` A-march routes.