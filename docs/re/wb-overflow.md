# W/B overflow: where the field-width cap comes from

Pass 107 relocated 353 W/B rows to White/Black and left 777 queued: 761 free-area
overflow (the reword is longer than the row's measured `max_len`, and the relocation
free zone is full at 8 bytes) plus 16 semantic skips. This slice answers the question
pass 107 did not ask: **where does the field width (`max_len`) come from, and is the
cap breakable?**

Tool: `tools/wbfield.py` - reports the cap source per row class against a built ROM;
`--json PLAN` writes the widen plan. Probe: `python3 -X utf8 tools/wbfield.py`.

## Verdict

The cap is **the packer's packing, not a runtime or record cap** - and it is breakable:
539 of the 759 overflow rows can widen in place into the orphaned JP tail their own
row already owns. Nothing ships this pass because every widen-able tsumego row renders
on a screen **no key route reaches** (the tsumego problem screens), and the repo ruling
is that a reword ships only scratch-proven on-screen. See "Why nothing ships".

## The cap is the packer's layout (verified)

TSV semantics (`tools/scriptmap.py`): `en_offset`/`max_len` point into the **built**
ROM. `max_len` = the string + NUL, measured to the next non-NUL byte. v0.3 wrote each
EN string over the original JP string; where the EN is shorter than the JP it replaced,
the leftover JP - the **orphan tail** - sits after the EN's NUL. The pointer in the XML
references the EN string's start; nothing references the tail.

So the "field" is not a fixed width or a runtime limit. It is the gap to the next live
byte. A row's real capacity is its **region** (`next_row_off - off`), and the orphan
tail is dead slack a reword can grow into. The binding cap for a reword is therefore
the region, and `max_len` only looks tight because the pool is packed.

Sample row 0x286670 (widen class), read off the built ROM:

- stored: `"B's turn. How to capture W?"` + NUL (`max_len` 28), then the orphan JP
  tail `\x8e\xe6\x82\xea\x82\xdc\x82\xb7...` (the original Japanese remainder);
- reword `"Black's turn. How to capture White?"` (35 B) grows over the tail's head;
  the region check and the pointer scan below prove the newly covered bytes are dead.

## Not a record (unlike the dialog geometry)

The task hypothesis - that pass 60/85's dialog geometry lives in stage/ROM-editable
records (the 0x3c5a34 band), so the field might too - does not hold here. These notation
and tutorial rows are pool strings; their cap is the packer's field, not a draw-path
record. There is no width/scale flag to flip: pass 100 found none for the kifu row's
runtime geometry, and here the cap is pure data layout (verified: `max_len` tracks the
next non-NUL byte, and the region - not any record - is what a reword must fit).

## Row classes (`tools/wbfield.py`, built ROM, frontier 0x7ffff8)

| class | count | zones | meaning |
|---|---|---|---|
| widen | 539 | 538 tsumego + 1 v0.3 | orphan tail has slack: reword fits in place (need min 3 / median 8 / max 14 B) |
| region | 198 | 133 tsumego + 65 v0.3 | packed against the next row: the reword would clobber the neighbour |
| pointed | 22 | 22 tsumego | a pointer targets the orphan tail: widening would repoint live data |
| semantic | 16 | - | wbreword's skips (jp 勝 = wins; fullwidth A-Z diagram labels) |

759 overflow rows ≈ the 761 of the pass-107 count (the 2-row delta: rows whose reword
already fits, `need <= 0`). The 65 v0.3 region rows are the multi-line diagram strings
v0.3 relocated up to 0x7FBB09+ and packed tight (region == `max_len`, no tail). The 22
pointed rows are blocked conservatively - the pointer scan is a superset (any
0x08xxxxxx value at any offset counts), so it can only over-block; a tighter check
(XML pointer locations only) might free a few, but not worth it before the widen class
ships.

## The widen mechanism (byte-proven, not shipped)

For a widen row, write the reword at `off` and NUL-terminate; it overwrites the head of
the orphan tail. Safety is two checks, both in `tools/wbfield.py`:

1. **region** - `off + len(new) + 1 <= next_row_off`: the reword stays inside the row's
   own territory, never touching the next row;
2. **unpointed** - no 4-byte LE value in `[0x08000000, 0x08800000)` targets the newly
   covered bytes `[off + len(en) + 1, off + len(new) + 1)`. A numpy scan over every
   offset, so it is a conservative superset of the real pointer table: it can only
   over-block, never under-block. No false negatives => the 539 widen rows are safe.

Byte-level proof on the sample row: 33 bytes changed, all inside the row's region; the
next row and every pointer read back intact.

## Why nothing ships: no route to the tsumego screens

All 538 widen-able tsumego rows render on the tsumego (詰碁) problem screens, and **no
key route reaches them**:

- the room hub (the game's real main menu) is walk-to-an-object navigation; the mode
  labels (freeplay / story / multiplayer / archive / exit / tsumego / home) are story
  intro plates the hub frame does not display (`docs/re/graphics.md` §Room hub);
- earlier passes hunted the hub cold for the mode menu
  (`tools/routes/room_keys.txt`: "hunt the gallery / mode menu"); the gallery is "gated
  behind played games ... unreachable cold", and tsumego is likewise not reachable cold;
- the tsumego menu XML (difficulty Easy/Medium/Hard/Expert, "Choose from A/B/C",
  "Play the next move") implies a multi-step navigation from the hub to an object no
  route documents yet.

The reword also lengthens each line (W -> White adds 4 B per token) while the `↓`
breaks were placed for the original text, so even with a route the on-screen proof
(no clipping / overlap on the touched problems) is the real gate. With no route, that
proof is impossible, so no TSV row changes this pass.

## What a future pass needs

1. **a route**: room hub -> the tsumego object -> difficulty -> a problem screen
   (navigation archaeology; a savestate/warp may be needed);
2. **on-screen proof**: before/after shots of the touched problem screens, checking the
   longer reworded lines do not clip or overlap;
3. **build bookkeeping**: `text2.py`'s `insert` writes in place only when
   `len(data) + 1 <= max_len`, else it rejects ("no pointers to repoint"). Shipping the
   widen means either bumping the row's `max_len` in the TSV so the build check (which
   recomputes `max_len` from the build) still matches, or a text2.py widen path. The
   invariant to preserve is the region check above.

## The region + pointed rows

The 198 region rows are genuinely blocked (no tail - packed against the neighbour):
rewording them needs relocation (free zone full) or a new free region. The 22 pointed
rows are conservatively blocked. Neither is worth effort until the widen class ships and
is on-screen proven.

## Route hunt negative (2026-12-08, TsumegoRoute slice)

A bounded cold-boot hunt (artifacts `work/qa/tsg/`) found **no key route to a tsumego screen**,
so the widen class still has no on-screen proof path:

1. **Hub**: only four interactive objects exist on a fresh SRAM (freeplay bubble, link-play
   bubble, archive panel, exit door); book/dresser/bed/monitor are inert and every hub walk
   route in `tools/routes/` was re-walked as probes. No tsumego object in the hub frame.
2. **Town map**: with the seeded win9 save, A on the desk monitor **21 times** (not 20, not 22)
   reaches the town map - the first route ever to it, now `tools/routes/townmap.txt`. A on a
   yellow bracket enters a location: school opens a dialogue scene then dumps back to the hub;
   no difficulty menu, problem board or tsumego UI on any location tested.
3. **ROM text**: every 詰碁 string is a story-dialogue line (0x68444 table head; packed runs at
   0x271a4f/0x27509d/0x276cda/0x27e650 incl. grandpa's quiz). No 詰碁 map bubble exists: the
   widen-able rows belong to late-story gated events.

Consequence: the 538 widen rewords stay unshipped until a proof path exists - either a
story-progression checkpoint save that reaches a tsumego event, or a user playtest observation
of the screen. The map route is save-checkpoint sensitive (story runs write back SRAM); restore
`work/qa/tsg/w9p.sav` fresh before re-running it.