## Pass 77 (2026-11-29): the kana-ink gate is pinned counts, not zero

Mirrors game 2's pass 90: `tools/qa_shots.py` now runs `tools/kanahunt.py --only shot` after the
shot loop and compares per-shot hit counts with `tools/qa_kana.tsv` (19 rows, committed). A new
shot, a vanished shot or a changed count fails the battery; the table is rewritten only when it
does not exist yet.

The gate counts the **labelled** windows only - `kanahunt.py` sums hits from `mapA.tsv` (the
SJIS-labelled kana windows taken from the name-entry keyboard panel) and ignores `mapK/mapS/mapC`,
the unlabelled shape pools. Those pools are 8x8 fragments of 12x12 JP glyph bitmaps, so they match
ordinary Latin and chrome tiles: with them in, 16 of the English shots "hit" without any Japanese
on screen. They stay a triage tool, never a gate.

Even `mapA` is not clean: `name_entry` and `name_warn` hit 6 times each - the English keycaps are
8x8 cells whose ink equals a kana fragment. 0 hits on the other 17 shots. That is why the gate is
a pinned count and not zero: a real drawn-kana regression changes a count, the collisions cannot.

Driver change (`tools/kanahunt.py`): shot mode emits `kana\t<rel-path>\t<n>` per shot (mapA only)
and no longer exits 1 on hits - the battery's pinned table is the gate. Game 2's copy of the driver
adds `--labelled` for the same purpose, since its map mixes the pools in one file.
