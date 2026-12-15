# Pass 167 (2026-12-15): the marker hook site is the list-erase loop — the attr writer is elsewhere; trace landed, re-aim queued

## What was traced (verified this session)

| Item | Value | Evidence |
|---|---|---|
| Status's "obj#34/35 @ 0xbee84/0xe7f04" | **ROM art offsets, NOT OAM addresses** — claim corrected | objmap VRAM←ROM mapping |
| objmap VRAM←ROM | VRAM 0x13540/60/80/A0 ← ROM 0x080BEE84/EA4/EC4/EE4 (black, 4×8×8 @ 0x20 stride); VRAM 0x12D00…0x12D60 ← ROM 0x080E7F04/F24/F44/F64 (white) | `work/gfx/card/objmap_out.txt` |
| Marker geometry | black box(30,3) 16x16 tile 0x1AA pal3 prio0; white box(30,20) 16x16 tile 0x168 pal3 prio0 | `work/gfx/card/objmap_out.txt:14-15` |
| True OAM slots | #34/#35 → hardware OAM 0x07000110 / 0x07000118 | slot×8 from objmap numbering |
| Flush function | 0x08005F08 entry; sb = WRAM working-list base; count at [sb+8] | disasm committed build |
| Hooked loop (0x08005F44-5A) | per entry: r4 = list ptr; bl 0x08007460 with r1=0, r2=3 | disasm |
| COPY 0x08007460 semantics | zero-extends r1 halfword, `strh r1,[r0]` ×r2 → **with r1=0 this ERASES the list entry (consume), it is not the OAM writer** | disasm 0x08007460-72 |
| Real per-entry OAM-ish write in same fn | loop B 0x08005F98-FA8: halfword0 = (mask & w0) \| 0x100 only | disasm |
| Art-slot sharing | black ROM run 0x080BEE84 also feeds kifu icon row obj#60 (box 22,121, VRAM 0x13A40, second window); white run feeds obj#35 only in this frame; score row / dialogue mentions use separate mechanisms | objmap:40-41; ruling 42 |
| Gate | cave gate = exact triple (w0∈{3,20}, w1=0x401E, w2∈{0x0D98,0x0D68}); source restored after copy | `work/gfx/p167/p167_hook.py` |

## Key finding

The hook site built against is the **list-erase loop**. Widening list words there is wrong in
principle — entries are zeroed immediately after, and the attr1/attr2 (shape+tile) writer that
actually places the marker is **elsewhere and not yet located**.

## Scratch proof — NOT achieved (frozen runs), with root causes

- Built hook (bl → cave 0x0870A9CC, 108/124 bytes) + per-frame word paint (VRAM 0x06013E00/0x06014000,
  4x8 glyph font, 5 glyphs, widened 32x32 cell, tile bases 0x1F0/0x200).
- Bugs fixed en route: ldrh/strh imm encoding (offset//2), movrr encoding, literal-pool alignment, and
  **unbalanced push** (non-match path hit `pop` with no `push` → sp corruption → CPU freeze; proven by
  no-op bisect: values=originals still froze, self-diff(f031500,f040000)=0).
- After the push fix: **still frozen** (same self-diff 0). Harness sanity run of the committed ROM
  through the identical harness matched the committed baseline shot **pixel-perfect** at f040000
  (diff 0) and advanced frames normally → harness/route clean; scratch line at fault.
- Freeze-with-balanced-push not fully isolated before budget stop; moot for shipping because the site
  is wrong anyway.
- Shots (negative proof): `work/gfx/p167/shots_proof/proof_f031500.png`, `proof_f040000.png` (frozen
  board). Baseline: `work/gfx/p167/shots_harness_base/proof_f040000.png` (≡ committed).

## Neutrality argument (stage bytes)

Hook runs on every flush of every screen; gate matches only the exact marker triple; source entries
restored post-copy; tile 0x198/0x168+pal3 at x=30 is card-marker-unique art, so no other screen's list
contains the triple. Empirical classroom-route collateral **not run** (gap).

## Draft stage TSV

`work/gfx/p167/p167_marker_word.tsv` — 2 rows, `tsvverify.py`-verified vs committed build. **Draft
only; design superseded** (hooks the erase loop).

## Verdict and leads

Widen geometry itself remains sound (32x32 cell box x29..62 y2..52 excludes score row x≥70 and card
frame; word needs ≥20 px, bare W/B ruled out). The engine pass must re-aim: **cheapest next probe =
watchpoint on OAM 0x07000110+2 (attr1) at the card frame** — `tools/ramwatch.py` / `rambp.py` /
`pcbreak.py` exist (interfaces unread). Then re-point the hook at the true attr1/attr2 writer, keeping
the widen values (0xC01E / 0x0DF0 / 0x0E00) and the paint block as-is.

## Dead ends

Byte-search for 0x401E/0x0D98/0x0D68 immediates (14-16 coincidental hits each); plain `md.disasm` on
0x5EE0/0x5F6C ranges (invalid-byte stop → stepper needed); Go-stone repaint (declined, ruling 42);
no-op bisect (proved path, not values); harness-as-culprit (falsified by pixel-perfect committed run).

## Gaps (incomplete, not investigated further)

True attr1/attr2 writer address; scratch word-on-card shot; classroom collateral run; freeze root
cause at balanced push.