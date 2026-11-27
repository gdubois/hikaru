# Name entry (`gfx.name.keypad`, ruling-36 boot-mode hunt)

Findings from pass 68 (2026-11-27), probing the JP base ROM with `tools/nameentry_probe.py`
and `tools/mgba_run.py` pokes/dumps. Screens: route `tools/routes/name_entry.txt` family;
scene appears at f4570-4571 of `work/qa/p68/r_typed2.txt` (same boot keys as `boot.txt`-style
routes: 4 A/start presses then idle).

## State model (EWRAM, all confirmed by dumps)

- Scene block base `0x0200CFC8`, cleared every entry: caller `0x08021F90`,
  `bl 0x0800744C` at `0x08021F9C` memsets `0x2D4` bytes of 0 (dest `0x0200CFC8`, the loop
  body is `0x07454-0x0745C`), then a second `memset(D29C, 0, 0xC)`, then a -1 store loop over
  `0x0200CF0E..0x0200D006`. Pokes before the clear are lost; pokes after f4571 persist.
- Mode fields: u16 `0x0200D1D6` = panel id (1 = hiragana at boot, 0 after the 英数字 key),
  u16 `0x0200D1D8` = mode (`0` kana, `2` alphanumeric; katakana = 1 by the record layout).
  Together they are the only RAM pair that changes on a mode-button press.
- Art-object slots: chain head record ptr at `0x020051DC` (always `0x082CE970`), panel
  record ptr at `0x02005234` (`0x082CE980` kana / `0x082CE9A0` alnum). Both live in RAM only
  as these slots; no other RAM word holds either record address.
- Name string: NOT SJIS at boot - typed kana appear as SJIS pairs at `0x0200B155` and
  `0x0200DFF9` after presses; an empty name leaves no kana bytes anywhere.
- Script PC (the interpreter's stream pointer) lives at `0x0200CF78`.

## Script records (`0x082CEA60` = scene config, r7 at init)

- `0x082CEAB0`: boot stream `[40000000 082CE970, F0000000, F7040003 | AC0,AC4,AC8]`;
  `F7040003` branches to the three mode bodies:
  - body0 `0x082CEACC` `[40000000 082CE980, F8010004 00000000, F5000000 -> 082CEABC]`
  - body1 `0x082CEAE4` `[40000000 082CE990, F8010004 00000001, F5000000 -> 082CEABC]`
  - body2 `0x082CEAFC` `[40000000 082CE9A0, F8010004 00000002, F5000000 -> 082CEABC]`
  `40000000` = set art-object slot `0x02005234` to the operand; `F8010004 v` = store the
  mode pair from `v`; `F5000000` = continue the stream at the operand.
- Panel art records (all single-pair): `0x082CE970` (room plate `0x0833FF04/0x083DA054`),
  `0x082CE980` (kana grid `0x083403C4/0x083E3324`), `0x082CE990` (katakana grid
  `0x08340884/0x083E6274`), `0x082CE9A0` (A-Z grid `0x08340D44/0x083E9044`), all sharing
  the HG-03 ramp `0x08325940` (`0x325940`: `00034748 001000D0 ...`, 16 colours).
- Keypad button handlers: `F7030002` at `0x082CEB1C`/`0x082CEB20` branch per pressed key
  (`0x082CEB58`/`0x082CEB2C` bodies; `FC010003 n` arms/wait for key n).

## What works (proven on scratch ROMs, `work/qa/p68/pNN.gba`)

- Boot shows the A-Z grid art: point `0x2CE980/984` at `0x08340D44/0x083E9044` (p5, p24).
  Art-only edits of `0x2CE990/994` (kana1 -> alnum) are also safe on their own.
- The A-Z key press path (JP): mode pair -> (1,2), art slot -> `0x082CE9A0`, typing inserts
  latin (seen on the ta/pa screenshots); the kana typing inserts SJIS kana.
- `p21` edit (`0x2CEB24/28` -> body2): kana button presses no longer flip the panel -
  RAM stayed kana `(1,0)` on the press route (handler rewired, no crash).

## What fails (do not retry blind)

- `F8010004`'s value word in body0 (`0x2CEAD8`): any nonzero value freezes the interpreter -
  the per-frame script walk hangs at `0x0744C` fill loops and `run_frame()` never returns
  (black screen, single-step shows `0x29818-0x29824` spinning with the fill loop). p8/p11/p19
  all died this way; p11 proved it is not an art/mode mismatch (consistent alnum art +
  store 2 still dies).
- Poking the mode pair (`0x0200D1D6/D1D8`) at any time - before or after the init memset,
  with or without keeping it pinned - does NOT change typing: the composer glyph table is
  set by the key-press path (the `FC010003`-armed handler), not read live from the mode
  fields. Poking D1D8=2 during typing on the JP base still inserted kana (pokeB run).
- Swapping the `F704` table slots (`0x2CEAC0/AC4/AC8`) boots the body but leaves the mode
  pair kana (scratch2): typing stayed kana; pressing ANY mode button on the swapped table
  hard-crashes to black (frame counter advances, scene never renders).
- Cave hook (free space `0x087FC790`, `bl` at the init `0x21FA6` -> memset + `strh #2` at
  `0x0200D1D8`): boot hung even gated on `r7 == 0x082CEA60`; an ungated store into the
  scene block during an earlier scene's init corrupts that scene.

## Consequence for ruling 36

Ruling 36 (boot on the A-Z grid, kana unreachable) needs the composer-default patch: the
glyph table the `FC010003` key handler installs is the real target, and its selection is
still unidentified (no SJIS kana/latin keypad table found in ROM; the art atlases are not
the source - kana inserts against alnum art). Next pass: trace the `FC` handler
(`FC010003 n` op code, handler in the `0x22xxx` interpreter table `0x08022074`-indexed by
`[handler+3] byte - 0x11`) from a key-press frame and log which pointer it writes.
Until then the keypad keeps JP behaviour: kana boots, the (already English-labelled,
`patches/gfx_namebuttons.tsv`) A-Z button switches to latin typing.

## Probes

`tools/nameentry_probe.py` keeps the two reusable probes (scene-block store tracer and
interpreter-chain logger). One-shot scripts live in `work/qa/p68/` for the session only;
the conclusions above are the record.
