# Graphics (recon)

Format (from upstream `Script.java` readGraphic/writeGraphic): plain **4bpp GBA tiles**, 8x8 tiles = 32 bytes, tile map row-major `width x height` tiles, linear (not tiled swizzle): byte `i + j*4 + ww*32 + hh*32*width`, pixel nibbles packed 2/byte low-nibble-first. Palettes: 16 colors, 5th-gen RGB555; upstream keeps them in `docs/re/hikago/menu.act` (per `<palette index="N">`).

Already redrawn by upstream v0.3 (`docs/re/hikago/graphics/_<name>.bmp`, inserted at these ROM offsets):

| offset | size (tiles px) | pal | element |
|---|---|---|---|
| 0x04ffb04 | 4x8 = 32x64 | 13 | rankup2 banner |
| 0x04fff04 | 8x8 = 64x64 | 13 | rankup1 banner |
| 0x07e8948..0x07eede8 | 8x4 = 64x32 each, pitch 0x460 | 4 | map/location labels: freeplay, story, multiplayer, archive, exit, tsumego, home, haze_school, hikaru_house, go_classroom, heihachi_house, downtown, internet_cafe, go_salon, kaio_school, bookstore, akira_house, residential, classroom, go_club, shogi_club, gym, residential_1 (23 total, contiguous) |

Remaining Japanese graphics to find (survey in `docs/re/ui_inventory.md` once the tour lands): title screen art, menus drawn as tiles, banners, game over, credits, chapter/story cards.
