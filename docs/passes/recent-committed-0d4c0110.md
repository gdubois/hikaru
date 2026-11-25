## Recent (committed 0d4c0110)
- Rows 104-107: save-corruption/integrity/uninitialized messages + ゲーム開始
  (in place, ptrs 0x2D5038/58/A4, 0x2D4FA4). jp_left limit-9000 had missed them;
  full scans in work/re/jp_ptrs_*_full.txt. Tutorial JP leftovers = dead tails
  (upstream XML covers 0x2D52A0+/0x2D59C8+; 0x2D08 block unreferenced) — see
  docs/re/untranslated.md. tools/tilefind.py + tools/routes/* committed.

