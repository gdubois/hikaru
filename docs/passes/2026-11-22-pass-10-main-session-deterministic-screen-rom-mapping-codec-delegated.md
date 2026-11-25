## 2026-11-22 (pass 10, main session) — deterministic screen -> ROM mapping; codec delegated
- New tools: `tools/p6_vramfind.py` (which VRAM tile blocks exist verbatim in ROM),
  `tools/p6_bgrom.py` (BG-map cell -> VRAM -> ROM offsets), `tools/p6_blobs.py` (which
  `HG\3\0` label containers a screen decompressed), `tools/p6_montage.py` (4-8 route
  shots in one read). Routes: `modes.txt`, `hub_{a,desk,book,left}.txt`.
- Pass 9 corrected: the zero-box unions were noise. VRAM-block matching settles it —
  2175 of 2300 non-blank blocks on the name-entry screen are raw in ROM, and *every*
  Japanese label cell is in the 125 that are not. Their art exists only inside the HG
  type-03 containers, so the container codec is the single gate for the remaining
  graphics text (details in `docs/re/graphics.md` §Name-entry screen, §Screen -> ROM
  mapping recipe).
- Type-03 cracked by subagent `Hg03Codec` — and it is **not** the label art: each container
  is `16 + 2h` bytes of u16 RGB555 (**`h` = colour count**, a multiple of 16) DMA-copied
  verbatim into PAL RAM. 272 well-formed headers (my 187 came from filtering `h` as if it
  were a height; the earlier 273 double-counted a magic run inside a payload).
  `tools/hg03.py verify` matches 10 whole payloads against a palette dump; `encode` rewrites
  one at equal size and survives a round trip. Loader = chunked DMA pump at
  `0x0800540C-0x080054C0`; asset tables `0x2D14E0-0x2D1520` / `0x2D30AC-0x2D30F8` hold
  (type-01 index map, type-04, type-03 ramp, null) records.
- The hub's mode bubbles (Story / Free play / Exit) are first-set **text** and already
  English — confirmed by the user's playtest of `dist/hikago_english_incomplete.bps`.
  My "bubbles are graphics" note was a bad inference from an SJIS-only byte scan: first-set
  kanji are `0x8xxx` game tokens, only the second set is plain Shift-JIS.
- Name-entry labels are graphics for sure by a different test: 入力 / 平仮名 / 片仮名 /
  英数字 / 名前を入力 occur zero times in the ROM in any form, so they cannot be strings.
- Text scope re-audited and still complete: label offsets `0x68418`, `0x6850c`, `0x68514`,
  `0x2cf4a4`, `0x2d4f05`+ all have rows in `text/script.tsv` / `text/untranslated.tsv`,
  and the hub mode bubbles are covered by `text/script.tsv` (`0x6730c -> Story`).
- Colours are not pixels: forcing all 15 non-backdrop colours of the four ramps loaded at
  f6300 to saturated red/green/blue changed **0** pixels of `f006300.png`. The label pixel
  data is still unaccounted for (`p6_vramfind` rules out ordinary planar tiles anywhere in
  the ROM, so the layout differs: chunky 8bpp + BIOS `SWI 0x0E`/DMA C2K, row-major strips,
  or RLE — the type-04 all-`FF`/all-`11` payloads are solid fills). `Hg03Codec` re-tasked
  onto that; new tools `tools/hg03.py`, `tools/hg03_trace.py`, write-up
  `work/qa/codec/FINDINGS.md`.
- Build unchanged (`e540868bd87b01746d7d370eb1b8baa702e5483a`); `check.py` 17 passed
  1 skipped; `emu.py --smoke` ok on the shipped build.
- Handed the user a playtest build: `build/Hikaru no Go (English).gba` and
  `dist/hikago_english_incomplete.bps` (self-verified via `tools/bps.py make`; note
  `tools/release.py` named in AGENTS.md does not exist — the bps step is `bps.py make`).
- Next: decode the pixel container, then letter English label strips and prove it by
  re-running `p6_vramfind.py` on a fresh VRAM dump — the new blocks must appear.

