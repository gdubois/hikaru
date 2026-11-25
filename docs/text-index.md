# Text index

Every piece of text in the patch in one place. Source of truth: `docs/text-index.tsv`, cross-checked against the shipped patch stages by `tools/textindex.py` (run from `tools/check.py`'s pytest suite).
`RANGES` are ROM offsets in the post-text image; `*` means the whole write-set of `STAGE`. Notes are in the TSV only (`tools/textindex.py --dump ID`).

## painted (63)

ID | SCREEN | KIND | ENCODING | JP | EN | PALETTE | BOX | STAGE | RANGES | STATUS
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
gfx.archive.buttons | archive panel | BG tile art | 4bpp runs, 32x16 labels | 個別データ / 棋譜 / 終了 | DETAILS / GAMES / END | OBJ pal bank 0: 7 = teal (49,139,139), 6 = red (255,49,65) | archive button row | patches/gfx_labels.tsv | 0x4FF6B4+0x200,0x4FF8CC+0x100,0x4FF9E4+0x100 | painted
gfx.options.labels | options screen | BG tile art | 4bpp, 119 BG cells | 名前変更 / バックアップ初期化 / 終了 | RENAME / ERASE DATA / END | 1,2,3 outline; 4,5 AA; 6,7 body | 0x3C2044-0x3C2F84 | patches/gfx_labels.tsv | 0x3C2064+0xF40 | painted
gfx.namebuttons | name-entry screen | OBJ labels | 4bpp 8x8 tiles | 平仮名 / 片仮名 / 英数字 / 決定 | HIRA KANA / KATA KANA / A-Z 0-9 / OK | body 7, bg 0 | (114,144)-(235,156) | patches/gfx_namebuttons.tsv | * | painted
gfx.tabs | in-match SELECT bar | OBJ labels | 4bpp chunky (low nibble = left pixel), 4 tiles per 16x16 label | パス / 終局 / 投了 / 中断 / 待った / 初手 | PASS / END GAME / GIVE UP / PAUSE / UNDO / SET UP | ink 7 | (64,61) 16x16 cells | patches/gfx_tabs.tsv | 0x4F597D+0x83,0x4F5A00+0x80,0x4F5A80+0x80,0x4F5B00+0x80,0x4F5B80+0x80,0x4F5C00+0x80 | painted
gfx.barwords | in-match SELECT bar | OBJ strips | 4bpp 0x380 B baked strips | パス / 終局 / 投了 / 中断 / 待った / 初手 | PASS / END / RESIGN / PAUSE / UNDO / FIRST | ink 7 | (64,61) 112x16 canvas | patches/gfx_barwords.tsv | 0x4F5D4C+0x1500 | painted
gfx.bubble.pass | in-match bubble | HG\x05 record payload | 4bpp sentence strip | 1回 パスします | I WILL PASS THIS TURN. | body 15, stroke 1 | ink box (10,8,74,34) | patches/gfx_bubbles.tsv | 0x4F7284+0x900 | painted
gfx.bubble.resign | in-match bubble | HG\x05 record payload | 4bpp sentence strip | 投了します | I RESIGN. | body 15, stroke 1 | ink box (3,10,82,22) | patches/gfx_bubbles.tsv | 0x4F7BB4+0x6A0 | painted
gfx.bubble.pause | in-match bubble | HG\x05 record payload | 4bpp sentence strip | 対局を 中断します | PAUSING THE GAME. | body 15, stroke 1 | ink box (8,10,76,36) | patches/gfx_bubbles.tsv | 0x4F828C+0x900 | painted
gfx.bubble.confirm | in-match bubble | HG\x05 record payload | 4bpp sentence strip | 終局しても良いか 相手に確認します | I WILL CONFIRM WITH YOUR OPPONENT. | body 15, stroke 1 | ink box (6,9,119,35) | patches/gfx_bubbles.tsv | 0x4F8BB4+0x1080 | painted
gfx.bubble.takeback | in-match bubble | HG\x05 record payload | 4bpp sentence strip | 前回の自分の手番を 打ち直すことができます | YOU CAN TAKE BACK YOUR LAST MOVE. | body 15, stroke 1 | ink box (5,9,142,35) | patches/gfx_bubbles.tsv | 0x4F9C5C+0x1400 | painted
gfx.bubble.beginner | in-match bubble | HG\x05 record payload | 4bpp sentence strip | 初心者設定を変更 することができます | YOU CAN CHANGE THE BEGINNER SETTINGS. | body 15, stroke 1 | ink box (6,9,119,35) | patches/gfx_bubbles.tsv | 0x4FB084+0x1080 | painted
gfx.bubble.unreachable | in-match bubble | HG\x05 record payload | 4bpp sentence strip | 現在このメニューは 使うことができません | THIS MENU CANNOT BE USED RIGHT NOW. | body 15, stroke 1 | ink box (5,10,131,36) | patches/gfx_bubbles.tsv | 0x4FC12C+0x1400 | painted
gfx.marquee.nameentry | name-entry marquee | OBJ chunks | 4bpp 32x16 chunks, 7 per message | - | ENTER A NAME AND PRESS THE OK BUTTON | ink 1 (OBJ pal 5) | 224x16 canvas | patches/gfx_marquee.tsv | 0x4FD5AC+0x700 | painted
gfx.marquee.noname | name-entry marquee | OBJ chunks | 4bpp 32x16 chunks, 7 per message | - | NO NAME HAS BEEN ENTERED | ink 9 (OBJ pal 5) | 224x16 canvas | patches/gfx_marquee.tsv | 0x4FDCAC+0x700 | painted
gfx.rankup.left | rank-up banner | hikago.xml slot rankup1 (OBJ canvas) | chunky 4bpp, row-major 8x8 tiles | ランクが上がりました baked into the art | YOUR RANK / WENT UP | unknown (scene never seen): ink = JP kana stroke index 1, body 15 | 64x64 left block at 0x4FFF04 | patches/gfx_rankup.tsv | 0x4FFF04+0x800 | painted
gfx.rankup.right | rank-up banner | hikago.xml slot rankup2 (OBJ canvas) | chunky 4bpp, row-major 8x8 tiles | ランクが上がりました baked into the art | YOUR RANK / WENT UP | unknown (scene never seen): ink = JP kana stroke index 1, body 15 | 32x64 right cap at 0x4FFB04 | patches/gfx_rankup.tsv | 0x4FFB04+0x400 | painted
gfx.link.setup | match-setup menu | OBJ labels | 4bpp strip runs | 自動 | AUTO | body 7, edge 1 | ink box (1,0,31,15) | patches/gfx_matchlabels.tsv | 0x4EB1EC+0x100 | painted
gfx.link.setting | match-setup menu | OBJ labels | 4bpp strip runs | 設定 | SETUP | body 7, edge 1 | ink box (0,0,28,15) | patches/gfx_matchlabels.tsv | 0x4EB0EC+0x100 | painted
gfx.link.fx | match-setup menu | OBJ labels | 4bpp strip runs | 演出 | FX | body 7, edge 1 | ink box (1,1,30,58) | patches/gfx_matchlabels.tsv | 0x4EAABC+0x400 | painted
gfx.link.board9 | match-setup menu | OBJ labels | 4bpp strip runs | 九 | 9 | body 7, edge 1 | ink box (2,2,30,29) | patches/gfx_matchlabels.tsv | 0x4E6A74+0x200 | painted
gfx.link.boardword | match-setup menu | OBJ labels | 4bpp strip runs | 路盤 | BOARD | body 7, edge 1 | cell moved (207,0)->(170,0) | patches/gfx_matchlabels.tsv | 0x4E6634+0x400 | painted
gfx.link.black | match-setup menu | OBJ labels | 4bpp strip runs | 黒番 | BLACK | body 7, edge 1 | ink box (2,2,30,62) | patches/gfx_matchlabels.tsv | 0x4E729C+0x400 | painted
gfx.link.white | match-setup menu | OBJ labels | 4bpp strip runs | 白番 | WHITE | body 7, edge 1 | ink box (2,2,30,62) | patches/gfx_matchlabels.tsv | 0x4E769C+0x400 | painted
gfx.link.komi55 | match-setup menu | OBJ labels | 4bpp strip runs | 五 | 5.5 | body 7, edge 1 | ink box (1,3,31,28) | patches/gfx_matchlabels.tsv | 0x4EA474+0x200 | painted
gfx.link.komi | match-setup menu | OBJ labels | 3px FONT3 stretched 2x | 目半 | KOMI | body 7, edge 1 | 16x32 cell | patches/gfx_matchlabels.tsv | 0x4E9CF4+0x100 | painted
gfx.link.beginner | match-setup menu | OBJ labels | 4bpp strip runs | 初心者 | BEGINNER | body 7, edge 1 | ink box (2,2,62,31) | patches/gfx_matchlabels.tsv | 0x4E96DC+0x300 | painted
gfx.link.setup2 | match-setup menu | OBJ labels | 4bpp strip runs | 設定 | SETUP | body 7, edge 1 | ink box (0,0,31,15) | patches/gfx_matchlabels.tsv | 0x4E95DC+0x100 | painted
gfx.link.handicap | match-setup menu | OBJ labels | 4bpp strip runs | 置き石 | HANDICAP | body 7, edge 1 | ink box (0,0,47,15) | patches/gfx_matchlabels.tsv | 0x4E9434+0x180 | painted
gfx.link.none | match-setup menu | OBJ labels | 4bpp strip runs | 無 | NONE | body 7, edge 1 | ink box (1,2,29,30) | patches/gfx_matchlabels.tsv | 0x4E9234+0x200 | painted
gfx.link.game | match-setup menu | OBJ labels | 4bpp strip runs | 対局 | GAME | body 7, edge 1 | ink box (0,0,30,15) | patches/gfx_matchlabels.tsv | 0x7EF0A0+0x100 | painted
gfx.link.start | match-setup menu | OBJ labels | 4bpp strip runs | 開始 | START | body 7, edge 1 | ink box (4,1,60,29) | patches/gfx_matchlabels.tsv | 0x7EF1A0+0x400 | painted
gfx.link.linksetup | link-cable menu | OBJ labels | 4bpp strip runs | 設定 | SETUP | body 7, edge 1 | ink box (0,0,29,15) | patches/gfx_matchlabels.tsv | 0x4F30BC+0x100 | painted
gfx.link.link | link-cable menu | OBJ labels | 4bpp strip runs | 通信 | LINK | body 7, edge 1 | ink box (1,0,31,15) | patches/gfx_matchlabels.tsv | 0x4F31BC+0x100 | painted
gfx.link.connect | link-cable menu | OBJ labels | 4bpp strip runs | 接続 | CONNECT | body 7, edge 1 | ink box (3,1,60,29) | patches/gfx_matchlabels.tsv | 0x4F32D4+0x400 | painted
gfx.link.returnhome | link-cable menu | OBJ labels | 4bpp strip runs | 自宅へ戻る | RETURN HOME | body 7, edge 1 | ink box (1,0,73,15) | patches/gfx_matchlabels.tsv | 0x4F36FC+0x280 | painted
gfx.obj.board | match-setup menu | OBJ placement record | u16 x,y pair inside a used-OBJ record | - | - | - | cell (207,0)->(170,0) | patches/gfx_matchlabels.tsv | 0x2C984C+0x4 | painted
gfx.match.sizes | match-setup board sizes | OBJ labels | 4bpp strip runs | 三 / 十 | 3 / 1 | body 7, edge 1 | 十 (143,2) 4x4, 三 (175,2) 4x4 | patches/gfx_matchlabels.tsv | 0x4E6E74+0x200,0x4E7074+0x200 | painted
gfx.match.komi | match-setup komi values | OBJ tile art (ring komi-node value cell) | 4bpp planar; 32x32 canvas = 16 x 8x8 tiles at 0x20 stride; record = canvas-0x30 header | 三 / 四 / 六 / 七 目半 + コミ 無 | 3.5 / 4.5 / 6.5 / 7.5 + KOMI NONE | OBJ pal bank 2: 0 transparent, 15 body, 13 outline, 12 halo | digit (24,92) 32x32; 目半 (56,108) 16x32; no-komi pair (24,91) 16x32 + (40,107) 32x32 | patches/gfx_matchlabels.tsv | 0x4E9AF4+0x200,0x4E9DF4+0x200,0x4E9FF4+0x200,0x4EA274+0x200,0x4EA694+0x200,0x4EA894+0x100 | painted
gfx.hud.tsumoji | in-match top-right plate | BG art, 8bpp | plain 64-byte blocks, one byte per pixel; byte->pixel map committed as tools/plate_map.tsv | 対局 | GAME | ink byte 54 (the value the Japanese ink used) | label area (196,3)-(218,9) | patches/gfx_plate.tsv | 0x3A9CC0+0x140,0x3A9EC0+0x140 | painted
gfx.match.padtitles | match-setup ring pads | OBJ tile art | 4bpp chunky, 32x16 canvas = 2 kanji (some cells 16x8 half-height) | 盤面選択 / 手番選択 / 手合割設定 / コミ設定 / 自動設定選択 / 演出表示切替 / 対局設定 | BOARD / COLOR / KOMI / AUTO SETUP / EFFECTS / GAME + SETUP per 32x16 cell | OBJ pal bank 2 upper half: 8-9 outline, 12 mid grey, 14-15 body, 0 transparent | ring centre strip (79,64)-(225,96) | patches/gfx_matchlabels.tsv | 0x4EB40C+0x100,0x4EB50C+0x100,0x4EB62C+0x100,0x4EB72C+0x100,0x4EBD9C+0x100,0x4EBE9C+0x100,0x4EBFC4+0x100,0x4EC0C4+0x100,0x4EC1C4+0x100,0x4EC2EC+0x100,0x4EC3EC+0x100,0x4EC4EC+0x100,0x4F0864+0x100,0x4F0964+0x100 | painted
gfx.match.padentries | match-setup ring pads | OBJ tile art | 4bpp chunky, 32x16 canvas = 2 kanji; 九 / 無 cells are 16x16 | 九 / 十三 / 十九 (board pad) + 黒番 / 白番 / ニギリ / 無 (colour pad) | 9 / 13 / 19 + BLACK / WHITE / NIGIRI / NONE | OBJ pal bank 1: 0 transparent, 7 body, 1 highlight (same bank as the shipped value plates) | pad lattice cells (112,53) (129,71) (147,89) (179,89) | patches/gfx_matchlabels.tsv | 0x4EC60C+0x80,0x4EC6F4+0x100,0x4EC8BC+0x100,0x4ECA84+0x100,0x4ECC4C+0x100,0x4ECE1C+0x80,0x4ECE9C+0x100 | painted
gfx.match.hcaptitle | match-setup handicap pad | OBJ tile art | 4bpp chunky, 32x16 canvas = 2 kanji (two 16x8 half cells) | 手合割設定 + the two 定 copies | HANDICAP / SETUP (the 16x16 定 cells blanked) | OBJ pal bank 2 upper half: 8-9 outline, 12 mid grey, 14-15 body, 0 transparent | ring centre strip (79,64)-(225,96), handicap pad | patches/gfx_matchlabels.tsv | 0x4EB854+0x80,0x4EB8D4+0x200,0x4EBAFC+0x80 | painted
gfx.match.begheader | match-setup beginner page | OBJ tile art | 4bpp OBJ canvas, 0x20 tiles; contiguous in ROM with its neighbours | 対局設定 (big green breadcrumb under the ring) | GAME + SETUP | OBJ pal bank 2 | (34,126) 64x32 + (98,142) 32x16 | patches/gfx_begpage.tsv | 0x4F0344+0x100,0x4F0444+0x400 | painted
gfx.match.komirev | match-setup ring (komi node) | OBJ tile art (ring komi-node value cell) | 4bpp planar; 16x16 canvas = 4 x 8x8 tiles | 逆 | - (minus: the ring reads -3.5 / -6.5 / -7.5 across the two cells) | OBJ pal bank 2 | (8,106) 16x16, left of the digit | patches/gfx_matchlabels.tsv | 0x4E9A74+0x80 | painted
gfx.match.hcapvalues | match-setup ring (handicap node) | OBJ tile art (ring handicap-node value cell) | 4bpp planar; 32x32 canvas = 16 x 8x8 tiles at 0x20 stride; record = canvas-0x30 header | 二 / 三 / 四 / 五 / 六 / 七 / 八 / 九 | 2 / 3 / 4 / 5 / 6 / 7 / 8 / 9 (with STONES from gfx.match.hcapwords) | OBJ pal bank 2 | (172,126) 32x32 | patches/gfx_matchlabels.tsv | 0x4E8204+0x200,0x4E8404+0x200,0x4E8604+0x200,0x4E8A04+0x200,0x4E8C04+0x200,0x4E8E04+0x200,0x4E9004+0x200,0x4E8804+0x200 | painted
gfx.match.hcapone | match-setup ring (handicap node) | OBJ tile art (ring handicap-node value cell, 1-stone head) | 4bpp planar; the 32x16 glyph half of a 0x100 slot = 8 x 8x8 tiles | 一 | 1 | OBJ pal bank 2 | (172,126) - the 32x32 value cell, glyph in its upper 32x16 | patches/gfx_matchlabels.tsv | 0x4E8004+0x100 | painted
gfx.match.hcapwords | match-setup ring (handicap node) | OBJ tile art (ring handicap-node value cell) | 4bpp planar; 16x16 canvas = 4 x 8x8 tiles | 子 / 置 | STONES | OBJ pal bank 2 | (204,142) + (220,142) 16x16 | patches/gfx_matchlabels.tsv | 0x4E8104+0x100 | painted
gfx.match.padstone.none | match-setup komi / handicap pads | OBJ tile art (pad stone grid) | 4bpp 16x16 canvas (0x80) | 無 | NONE | OBJ pal bank 1 stone body | (129,89) 16x16 in both pads' stone grid | patches/gfx_matchlabels.tsv | 0x7F1820+0x80 | painted
gfx.match.begtitle | match-setup beginner page | OBJ tile art | 4bpp OBJ canvas, 0x20 tiles; contiguous in ROM with its neighbours | 初心者設定 (page header: 初 32x32 + 心者 + 設定) | BEGINNER + SETUP | OBJ pal bank 2 | (0,4) 32x32 + (32,4) 32x16 + (64,4) 32x16 | patches/gfx_begpage.tsv | 0x4F28EC+0x300,0x4F27EC+0x100 | painted
gfx.match.begon | match-setup beginner page | OBJ tile art (value cell) | 4bpp OBJ canvas, 0x20 tiles; contiguous in ROM with its neighbours | ON | - | OBJ pal bank 2 | (32,20) 32x16 | patches/gfx_begpage.tsv | 0x4F26EC+0x100,0x4EAFEC+0x100 | painted
gfx.match.begmizan | match-setup beginner page | OBJ tile art | 4bpp OBJ canvas, 0x20 tiles; contiguous in ROM with its neighbours | 目算 (label over the big ON/OFF) | COUNT | OBJ pal bank 2 | (4,42) 32x16 | patches/gfx_begpage.tsv | 0x4F1E8C+0x100 | painted
gfx.match.begoff | match-setup beginner page | OBJ tile art (value cell) | 4bpp OBJ canvas, 0x20 tiles; contiguous in ROM with its neighbours | OFF (big) | - | OBJ pal bank 2 | (0,58) 64x32 | patches/gfx_begpage.tsv | 0x4F1F8C+0x400 | painted
gfx.match.beghint | match-setup beginner page | OBJ tile art | 4bpp OBJ canvas, 0x20 tiles; contiguous in ROM with its neighbours | ヒント (vertical label) | HINT | OBJ pal bank 2 | (2,94) 32x64 | patches/gfx_begpage.tsv | 0x4F0C2C+0x400 | painted
gfx.match.beghintnone | match-setup beginner page | OBJ tile art (value cell) | 4bpp OBJ canvas, 0x20 tiles; contiguous in ROM with its neighbours | 無 (ヒント off) | NONE | OBJ pal bank 2 | (27,99) 32x16 | patches/gfx_begpage.tsv | 0x4F122C+0x100 | painted
gfx.match.begwarn | match-setup beginner page | OBJ tile art | 4bpp OBJ canvas, 0x20 tiles; contiguous in ROM with its neighbours | 警告 (vertical label) | WARNING | OBJ pal bank 2 | (208,72) 32x64 | patches/gfx_begpage.tsv | 0x4EF3A4+0x400 | painted
gfx.match.begwarnoff | match-setup beginner page + match-setup ring pads | OBJ tile art (value cell) | 4bpp OBJ canvas, 0x20 tiles; contiguous in ROM with its neighbours | OFF (small) | - | OBJ pal bank 2 | (176,100) 32x16 on the beginner page; (70,4) and (121,55) 32x16 on the ring/pad screens | patches/gfx_begpage.tsv | 0x4EF7A4+0x100,0x4EAEBC+0x100,0x4EB2EC+0x100,0x4F2BEC+0x100,0x7F0F68+0x100 | painted
gfx.match.begnormal | match-setup beginner page | OBJ tile art | 4bpp OBJ canvas, 0x20 tiles; contiguous in ROM with its neighbours | ノーマル (label) | NORMAL | OBJ pal bank 2 | (160,2) 16x32 + (176,2) 64x32 | patches/gfx_begpage.tsv | 0x4EDBD4+0x500 | painted
gfx.match.begterr | match-setup beginner page | OBJ tile art | 4bpp OBJ canvas, 0x20 tiles; contiguous in ROM with its neighbours | 地合表示 (label: 地合 + 表示) | TERRITORY | OBJ pal bank 2 | (160,24) 32x16 + (192,24) 32x16 | patches/gfx_begpage.tsv | 0x4ED07C+0x200 | painted
gfx.match.begundo | match-setup beginner page | OBJ tile art | 4bpp OBJ canvas, 0x20 tiles; contiguous in ROM with its neighbours | 待った (label: 待 + った) | UNDO | OBJ pal bank 2 | (142,126) 32x32 + (174,142) 32x16 | patches/gfx_begpage.tsv | 0x4EFC7C+0x300 | painted
gfx.match.begundoyes | match-setup beginner page | OBJ tile art (value cell) | 4bpp OBJ canvas, 0x20 tiles; contiguous in ROM with its neighbours | 有 (待った on) | YES | OBJ pal bank 2 | (210,142) 16x16 | patches/gfx_begpage.tsv | 0x4EFBFC+0x80,0x7F18C8+0x80 | painted
gfx.freeplay.panel | free-play board, right column | canvas art (linear pool) | 8bpp pool, one byte per screen pixel, 0x200 per 8 screen rows; each 0x20 entry = one 4x8 strip, 4-px groups stepping x every other group (diagonal column-pair order, not a tile sheet) | アゲハマ / モクスウ, twice each | PRISONERS / MOVES | colour index 0x38-0x5f: 0x3f white label ink, 0x40-0x5f plate grey-lavender ramp (0x40 dark -> 0x5f light) | labels x185-215, 7 rows: y79-85 / 95-101 (top box), y124-130 / 140-146 (bottom); plate runs to x234 | patches/gfx_panel.tsv | * | painted
gfx.rankdown.bubble | post-game result scene | rank-DOWN bubble (scene object record 0x321E14) | chunky 4bpp, row-major 8x8 tiles | ランクが下がりました baked into the art | YOUR RANK / WENT DOWN | seen in the pass-56 shot: body light cream, outline purple, ink = kana stroke index 1 near-black | 96x64 bubble: 64x64 left block at 0x500B24 + 32x64 right cap at 0x500724 (art field 0x500704 is the block's HG header, untouched) | patches/gfx_rankdown.tsv | 0x500704+0xC20 | painted
gfx.linkmsg.atlas | link-cable dialog atlas, sibling records (failure + waiting label) | HG-04 label-atlas records: the sibling link dialogs (not plumbing, not duplicates) | 4bpp HG-04 records, chunky 4bpp tiles | 通信に失敗しました + CHECK THAT THE CABLE IS / CONNECTED CORRECTLY (failure record); 接続中です (label record) | LINK FAILED. / CHECK THAT THE CABLE IS / CONNECTED CORRECTLY.; CONNECTING... | BG bank 0 nibble roles read off the shipped screen: 15 white fill, 1 outline, 0 plate (blue on the shipped palette, red on the error palette) | (32,40)-(208,104); label record (80,56)-(176,88) | patches/gfx_linkmsg.tsv | 0x3C2FA4+0x20,0x3C4264+0x4C0,0x3C4734+0x1300 | painted

## shipped (6)

ID | SCREEN | KIND | ENCODING | JP | EN | PALETTE | BOX | STAGE | RANGES | STATUS
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
text.script | all screens | engine | shift_jis, 4-byte GBA pointers | every script/HUD string | see text/script.tsv | n/a | - | text/script.tsv | file:text/script.tsv | shipped
text.leftovers | HUD, gallery, menu, tsumego | engine | shift_jis | second-set JP strings | see text/untranslated.tsv | n/a | - | text/untranslated.tsv | file:text/untranslated.tsv | shipped
text.upstream | all screens | engine | upstream v0.3 BPS | - | - | n/a | - | patches/hikago_v0.3_text.bps | file:docs/re/hikago/hikago.xml | shipped
gfx.archive.records | archive panel | OBJ tile art | 4bpp run, 32x16 label | 対局記録 | RECORDS | OBJ pal bank 0 remapped on the settled panel: 8-15 act as a grey ramp (f13000 probe, 4px bands tile-packed): 8->lum 41, 9->74, 10->107, 11->132, 12->148, 13->177, 14->214, 15->255, 0->plate 215; JP uses 8-15, EN ink 8 | archive title slot | patches/gfx_labels.tsv | 0x4FEC74+0x200 | shipped
gfx.linkmsg.dialog | link-cable dialog message | chunky 4bpp tile atlas | chunky 4bpp, low nibble = left pixel, index 0 draws transparent | three lines of kana system message | STARTING LINK PLAY. / CHECK THAT THE CABLE IS / CONNECTED CORRECTLY. | per-cell OBJ palette: white ink, dark-blue outline, index 0 frame | (32,40)-(208,104) | patches/gfx_link_dialog.tsv | 0x3C2FF4+0x1260 | shipped
gfx.banners.v03 | mode/location banners (23 labels) | BG tile art shipped by the upstream patch | 4bpp | - | English already in the v0.3 BPS | - | 0x7E8948-0x7EE988 | patches/hikago_v0.3_text.bps | file:docs/re/hikago/graphics/ | shipped

## dead (2)

ID | SCREEN | KIND | ENCODING | JP | EN | PALETTE | BOX | STAGE | RANGES | STATUS
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
gfx.match.deadtwins | match-setup menu | (dead) duplicate label runs | 4bpp strip runs | - | - | - | - | - | 0x4E7E9C+0x168 | dead
gfx.match.beghint3choice | beginner setup page, HINT value (the other choice) | OBJ tile art | 4bpp chunky, 32x16 canvas = 2 kanji | 三択 | - | OBJ pal bank 2 (grey/white ink family, body 15 / edge 8) | (27,99) 32x16 - the same cell 無 0x4F122C paints | - | 0x4F10AC+0x100 | dead

## kept-jp (5)

ID | SCREEN | KIND | ENCODING | JP | EN | PALETTE | BOX | STAGE | RANGES | STATUS
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
gfx.scene.signage | tatami room, club room | prop/background art | BG tiles | 掛け軸 scroll, 将棋部 banner, blackboard | KEPT Japanese | - | - | - | - | kept-jp
gfx.title.brushkanji | title screen | logo + splash art | BG tiles | ヒカルの碁 GO! logo, yellow brush kanji 進藤 at (14,8)-(82,128) | KEPT Japanese | - | (14,8)-(82,128) | - | - | kept-jp
gfx.splash.opponent | ranked-match intro | manga-style name splash | BG art + face illustration | brush kanji 塔矢 / アキラ (Touya Akira) | KEPT Japanese | - | (0,0)-(90,160) | - | - | kept-jp
gfx.match.padstones | match-setup handicap / komi pads | OBJ tile art (pad stone grid) | 4bpp 16x16 canvas (0x80) inside 0x98-stride records, table 0x7EF000-0x7F1900 | digits 1-9 (Latin) on the stones + 無 | no change for the digit faces | OBJ pal bank 1 stone body; pal3 0x7EF000 = shared blank stone | 3x3 stone grid (94,53)-(145,97); komi and handicap pads share one grid | - | 0x7F1100+0x80,0x7F1198+0x80,0x7F12C8+0x80,0x7F1360+0x80,0x7F13F8+0x80,0x7F1490+0x80,0x7F1528+0x80,0x7F15C0+0x80,0x7F1658+0x80,0x7F16F0+0x80,0x7F1788+0x80 | kept-jp
gfx.hub.mangacover | room hub / modes / archive desk | room prop art (manga cover) | HG 8bpp verbatim, container 0x5C5640+0x5D340 | red display-style lettering, 3-4 glyphs top-left of the cover plus a red mark at its right edge; not legible | KEPT Japanese | - | (77,100)-(120,140) | - | - | kept-jp

## out-of-scope (3)

ID | SCREEN | KIND | ENCODING | JP | EN | PALETTE | BOX | STAGE | RANGES | STATUS
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
gfx.linkname.plate | name plate on the link menu | engine text (OBJ glyph bank - per-screen kana font copy) | 4bpp tiles, copied verbatim to OBJ VRAM 0x12000-0x1207F | player name (placeholder kana) | - | - | (26,8)-(58,24) | - | 0x093304+0x80 | out-of-scope
gfx.hud.namelabel | in-match right panel top | engine name record under OBJ priority 3 | shift_jis name record | 藤崎あかり | Akari (text/script.tsv row 53, pointer 0x67888) | - | 5 OBJ cells x193-225 y71 | - | - | out-of-scope
gfx.name.keypad | name-entry screen | kana keypad grid | BG/OBJ tiles | ひらがな/カタカナ grid (いうえおか…) | kept as the input method | - | (10,60)-(230,140) | - | - | out-of-scope

## nothing (4)

ID | SCREEN | KIND | ENCODING | JP | EN | PALETTE | BOX | STAGE | RANGES | STATUS
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
gfx.linkmsg | link-cable dialog atlas, unwritten parts | (dead) atlas plumbing + dead tail of the dialog record | 4bpp HG-04 record tiles DMA'd to BG char VRAM 0x08000-0x09300 (BG layer, NOT OBJ) | three lines of kana system message | - | - | (32,40)-(208,104) | - | 0x3C2FC4+0x10,0x3C2FD4+0x20,0x3C4254+0x10 | nothing
gfx.rank.letters | gallery Rank plate | OBJ tile art inside a shared plate tileset | 4bpp interleaved with illustration tiles | Rank (Latin already) | - | - | - | - | 0x06A400+0x800 | nothing
gfx.hub.pseudotext | room hub monitor | decorative pseudo-text | 3-4 px pseudo-glyphs | - | nothing to paint | - | - | - | - | nothing
gfx.hub.wallpicture | room hub / modes / archive wall | wall picture (brush scribble) | HG 8bpp verbatim, same container as gfx.hub.mangacover | purple/teal brush scribble in a frame | nothing to paint | - | (64,0)-(112,32) | - | - | nothing

