"""gfx_glyphs.py - the gfx painter family's glyph-ink core: canvas + text + style in, ink out.

Import only, no CLI.

The painter family kept re-deriving (or cross-importing from the wrong place) the
same four things at its call sites; the 2026-12-17 review named gfx_barwords.py,
gfx_bubbles.py and gfx_matchlabels.py as the leaks. This module owns them once:

- font-table lookup: the caller supplies the glyph table (the gfx_font faces);
  glyph()/draw()/text_width() do the charset check, so no painter re-writes
  "is this character in the table" again.
- ink-index derivation: edge_index() carries the family's one derived rule (a
  3 px face cannot carry its dark edge - pass 87).
- planar-vs-chunky 4bpp encoding and nibble order: decode_strip()/encode_strip()
  and tile_nibbles()/tile_bytes() front the shared gbagfx bit layouts. "chunky"
  is this family's OBJ-strip convention: 4 B/row, low nibble = left pixel.
  "gba" is GBA planar: 8 B/bitplane, MSB = left pixel. Writing a chunky strip
  with the planar layout is the pass-35 dash trap: the letters render as
  dashes and nothing errors.
- cell/pitch arithmetic: tile_xy() maps OBJ blocks to strip tile indices,
  fit() picks the largest whole scale that fits a cell, and text_width()/draw()
  do the pitch maths (gw*scale + gap per glyph).

Painters keep placement and scale only: where the canvas sits, which box gets
erased, what the outline pass does.

    import gfx_glyphs as GG
    xy = GG.tile_xy(blocks)
    cv, ox, oy = GG.decode_strip(rom[pay:pay + span], xy)
    ... erase, GG.draw(cv, text, px, top, glyphs, ink) ...
    out = bytearray(rom[pay:pay + span])
    GG.encode_strip(out, cv, xy, ox, oy)
"""
import sys

import gbagfx

TILE = 0x20  # bytes per 8x8 4bpp tile


def glyph_size(glyphs):
    """(width, height) of one glyph; every gfx_font table is uniform."""
    rows = next(iter(glyphs.values()))
    return len(rows[0]), len(rows)


def glyph(glyphs, ch):
    """One glyph's rows, or the family's exit when the table has no ch."""
    if ch not in glyphs:
        sys.exit("no glyph %r in gfx_font" % ch)
    return glyphs[ch]


def text_width(glyphs, text, scale=1, gap=1):
    """Pixel width of text at this pitch: gw*scale + gap per glyph, no trailing gap."""
    gw, _ = glyph_size(glyphs)
    return len(text) * (gw * scale + gap) - gap


def draw(canvas, text, x, y, glyphs, ink, scale=1, sy=None, gap=1):
    """Blit text at (x, y) in index ink: each '#' becomes a scale x sy block.
    Returns the set of painted (x, y) pixels - matchlabels' outline pass needs
    them; the single-line painters ignore it."""
    gw, gh = glyph_size(glyphs)
    sy = scale if sy is None else sy
    painted = set()
    px = x
    for ch in text:
        rows = glyph(glyphs, ch)
        for r in range(gh):
            for c in range(gw):
                if rows[r][c] != "#":
                    continue
                for dy in range(sy):
                    for dx in range(scale):
                        canvas[y + r * sy + dy][px + c * scale + dx] = ink
                        painted.add((px + c * scale + dx, y + r * sy + dy))
        px += gw * scale + gap
    return painted


def edge_index(edge, gw, fill):
    """The outline index for a face gw px wide: the 3 px set's letters sit 1 px
    apart, so its dark edge would fill every inter-letter gap and fuse the word
    into a blob (pass 87) - a 3 px face draws without one."""
    return fill if gw == 3 else edge


def fit(lines, box_w, box_h, glyphs, max_scale=3):
    """Largest whole scale whose lines fit the cell, 1 px gap preferred:
    (scale, gap, sy) or None when no scale satisfies the height."""
    gw, gh = glyph_size(glyphs)
    for scale in (3, 2, 1):
        if scale > max_scale:
            continue
        gap = next((g for g in (1, 0)
                    if all(text_width(glyphs, t, scale, g) <= box_w for t in lines)),
                   None)
        if gap is None:
            continue
        # the 3 px set lives in 16 px-wide cells, so it stretches taller to fill them
        sy = scale if gw != 3 else max(scale, min(2 * scale, box_h // gh))
        height = len(lines) * gh * sy + (len(lines) - 1) * (sy + 1)
        if height <= box_h:
            return scale, gap, sy
    return None


def tile_xy(blocks):
    """Tile index in the strip -> screen (x, y), for (first tile, x, y, tiles
    wide, tiles high) blocks laid row-major inside each OBJ cell."""
    m = {}
    for t, x, y, w, h in blocks:
        for k in range(w * h):
            m[t + k] = (x + 8 * (k % w), y + 8 * (k // w))
    return m


def decode_strip(span, xy):
    """Chunky 4bpp strip -> canvas: (rows, ox, oy). Low nibble = left pixel."""
    ox = min(x for x, _ in xy.values())
    oy = min(y for _, y in xy.values())
    w = max(x for x, _ in xy.values()) - ox + 8
    h = max(y for _, y in xy.values()) - oy + 8
    cv = [[0] * w for _ in range(h)]
    for t, (x, y) in xy.items():
        for r in range(8):
            for c in range(8):
                cv[y - oy + r][x - ox + c] = \
                    (span[t * TILE + r * 4 + (c >> 1)] >> ((c & 1) * 4)) & 15
    return cv, ox, oy


def encode_strip(out, cv, xy, ox, oy):
    """Canvas pixels back into the strip's tiles: read-modify-write one nibble
    at a time (low nibble = left pixel), so bytes outside xy survive."""
    for t, (x, y) in xy.items():
        for r in range(8):
            for c in range(8):
                v = cv[y - oy + r][x - ox + c]
                j = t * TILE + r * 4 + (c >> 1)
                out[j] = (out[j] & (0x0F if c & 1 else 0xF0)) | (v << ((c & 1) * 4))


def tile_nibbles(tile, fmt="chunky"):
    """One tile's bytes -> 64 row-major pixel indices (gbagfx bit layouts)."""
    return gbagfx.decode(fmt, tile)


def tile_bytes(pixels, fmt="chunky"):
    """64 row-major pixel indices -> one tile's bytes."""
    return gbagfx.encode(fmt, pixels)