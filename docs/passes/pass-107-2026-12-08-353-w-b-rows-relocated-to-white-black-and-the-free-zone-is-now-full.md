## Pass 107 (2026-12-08): 353 W/B rows relocated to White/Black and the free zone is now full

## The ask

Reword the remaining W/B strings - stone-count notation rows ("1W cannot escape..."), the
"at B" diagram rows and tutorial prompts - to the glossary's White/Black, via the proven
pass 101/103 relocation path. In place where the field has slack, relocated otherwise;
measure the free-area slack first and do not overflow it.

## Result: 353 reworded, 777 remain

- **353 rows reworded.** The pool is packed (`max_len` = string+1, gap 0 between
  neighbours - a `--fit` scan found only 3 of 1,130 rows with the field slack for a
  +4-byte reword), so the reword rides the relocation path: the string is chained into
  the free zone at the ROM end on a 4-byte-aligned destination and every caller pointer
  is repointed (text2.py's insert, the pass 101/103 machinery).
- **777 rows remain**, for two distinct reasons (wbreword dry run, re-confirmed this pass):
  - **761 - free-area overflow.** The free zone is full: the relocation frontier reached
    `0x7FFFF8`, leaving 8 unusable bytes to `ROM_END 0x800000`. These rows have neither
    the field slack for an in-place reword (field geometry) nor free-zone room for a
    relocation (overflow), so they stay W/B.
  - **16 - deliberate semantic skips.** 2 record-header rows (tsv 100, 1783) where "W"
    means *wins*, not White, and 14 fullwidth diagram point labels (Ｂ地点 - board
    coordinates, not colors). wbreword.py never rewords these by design.

## The relocation bug this pass had to fix first

`text2.py`'s `insert()` repoints a caller pointer when it *moves* a string, but a row
**already rekeyed** into the free zone by an earlier stage (TSV offset >= `RELOC_FLOOR` =
`0x7FC78C`, the first record pass 103 rekeyed) was written in place while the base ROM's
pointer still referenced the pre-rekey slot - so a fresh build would render the *old*
string on that row's screens. The +8-line fix repoints every pointer at or above
`RELOC_FLOOR` to the rekeyed offset on the in-place write; `tests/test_text2.py::
test_text2_rekeys_relocated_row` pins it (string lands at the rekeyed slot, the pointer
follows). Without it the 353 relocations - and the records pass 103 had already rekeyed -
would render pre-reword text.

## Verification

- **textreview (the rule gate):** wb family **1,130 -> 777** (-353). Zero regressions - a
  throwaway `git worktree` family comparison of HEAD vs the working tree shows variants 1,
  case 3, sentence 104, punct 19, stray 2 byte-identical before and after; only wb moved.
  `tools/textreview.py` exits 0.
- **wbreword dry run:** free zone full (frontier `0x7FFFF8`, budget 8B), 0 further rows
  reword; the 761 queued + 16 skipped (enumerated above) confirmed.
- **Apply path:** the relocations repoint every caller pointer; the rekeyed corpus verified
  with 0 mismatches / 0 pointer failures and is idempotent - a second pass rewords 0 (the
  dry run above).
- **On-screen:** the win-card route renders "Black +Res" on a scratch build
  (`work/gfx/p107/win/` against the v0.7 base `work/gfx/p107/win_old/`).

## Blocker (resolved) - committed

At session end `tools/check.py` was **1 failed, 331 passed, 6 skipped**: the only failure
was `test_the_pass_log_split_is_complete`, whose sole remaining violation was "on disk, not
listed" - this entry needed its line in `docs/status.md`'s Pass log (coordinator-owned).
Main added that line; `tools/check.py` went green (**332 passed, 6 skipped**) and the commit
landed per the commit-point rule - my files only (`tools/wbreword.py`, `text/script.tsv`,
`tools/text2.py`, `tests/test_text2.py`, this entry; not OptionsClean's `docs/re/*.md` /
`tools/gfx_*.py` / pass-106, not Main's `docs/status.md`). The 4 stale-build failures this
entry first recorded (`test_build_audit`, `test_build_pointers`, `test_script_tsv_offsets`,
`test_unedited_script_insert`) had already cleared - the build-side checks pass against the
current build, so no `build.py` rerun blocked the commit.

## Evidence (scratch, `work/gfx/p107/`)

- `win/scratch_gba_f043099.png` - the reworded win card ("Black +Res").
- `win_old/v07base_gba_f043099.png` - the same frame on the v0.7 base (before).
- `crt/scratch_gba_f009699.png`, `details/scratch_gba_f010699.png` - CRT and detail frames.