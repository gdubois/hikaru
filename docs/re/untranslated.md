# Untranslated text still in the v0.3 build

`jp_left.py --sjis` finds 2357 JP runs total, but only ~104 are pointer-reachable
(`--gba-ptrs`, lists in `work/re/jp_ptrs2.txt`; most other runs are story-script
data inside compressed blocks or asset-name tables). v0.3 translated the story
dialogue table (`hikago.xml`) but NOT this second set:

| group | ROM range | pointer table | examples |
|---|---|---|---|
| match HUD / status | 0x066FBE-0x06721C | 0x14315C-0x1431B8, 0x00CE14/30 | 終局です (game over), 整地中です (counting), アタリ表示, お薦め表示, 相手の手番です, 投了しますか, 中押し勝ち/負け, 碁石がなくなったので終了します, お待ちください, 通信エラー×2 |
| yes/no choices | 0x067164-0x06717C etc | inside tables above | はい / いいえ / する / しない |
| save-confirm | 0x067AC4, 0x068468 | (adjacent tables) | セーブデータを…上書きしてもよろしいですか (棋譜データ variant too) |
| display names | 0x067CA8-0x067CE4 | 0x144B08/0C/1C | 塔矢アキラ, 藤崎あかり, 進藤ヒカル |
| face/gallery labels | 0x067D60-0x0680CF | 0x144BF8-0x144F78 | ~50 expression names (ふくれっつら, 馬鹿にした笑い, …) — shown in archive gallery |
| pause/exit | 0x068E34-0x068E60 | 0x145944/50 | 中断する / しない ×2 |
| story bonus prompts | 0x28D6EC, 0x2CBDC0, 0x2E60BD | 0x1D7900, 0x2CCBFC, 0x2E5800 | tsumego prompts (奇数か偶数…, 黒の生き死にを選んで下さい) |
| archive/menu labels | 0x2CF4A4, 0x2D4F10-0x2D4F34, 0x2DD26B/78 | 0x2CFE1C, 0x2D4FA8-B4, 0x2DCB2C/40 | ランク, ギャラリ, イベント, ちびキャラ, 黒の地, 白の地 |
| misc | 0x067ABC, 0x068460 | 0x144AD0, 0x145284 | 棋譜データ, 友達(が いません) |

Notes:
- Strings are short (≤36 B). Japanese runs average ~30 B for up to 15 chars;
  English ASCII is 1 B/char, so most fit **in place** without repointing; the
  free-space trick (`0x7fade0`) is only needed for the few long ones.
- False positives at min 2: ペ機 (0x01D617), ヂ喫 (0x01DAF3), 麹高メ (0x440004) — skip.
- Face names: gallery display labels; translation needed for the archive/gallery UI.
- Multiplayer (通信エラー) strings: link-cable only; translate anyway (cheap).

## Update (found later, rows 104-107 now in text/untranslated.tsv)
- Save/system messages live at 0x2D4E54/0x2D4EA1/0x2D4ED8 + ゲーム開始 0x2D4F05;
  pointers sit in a table at 0x2D5038-0x2D50A4 (jp_left missed them at limit 9000;
  full scan: work/re/jp_ptrs_jp_full.txt — 2884 runs, almost all compressed-data
  false positives). English fits in place; inserted.
- Tutorial lesson text is covered by upstream hikago.xml (titles 0x2D52A0+, body
  0x2D59C8+); leftover JP runs between them (0x2D55EE+ etc.) are tails after
  NUL-terminated English = invisible, and the 0x2D0846+ JP block has no pointers
  (dead copy). Not translated on purpose.

## Re-check on the pass-76 build (2026-11-29)
`jp_left.py build/"Hikaru no Go (English).gba" --orig "rom/Hikaru no Go (Japan).gba" --sjis
--min 4`: 2,278 runs / 29,146 B unchanged - all of it relocated dead text. Adding
`--gba-ptrs` (keep only runs some aligned 0x08 pointer reaches): **0 runs**. The text layer of
the shipped patch is clean at ROM level; nothing here needs a pass. (Base must be the
non-Rev-1 dump - `build.py BASE`; scanning against Rev 1 reports 0 for the wrong reason, every
byte comparison fails on the shifted dump.)
