#!/usr/bin/env python3
"""screencheck.py - pixel predicates on routed screens: the gate for stable-but-wrong art.

qa_shots.py diffs the build against the Japanese base and catches CHANGES; art that
was wrong from the start (a glyph shipped without its apex row, a speaker name that
never took the yellow accent) diffs as SAME and sails through. This tool asserts what
routed screens must show, cold-booted through mGBA.

- options_apex: tools/routes/options.txt at f5900. The two A glyph cells of the
  ERASE DATA word (x80 and x128, y56-63; the cells pass 120 root-caused, x120
  re-attributed to the true first DATA A in pass 125 - the x120 cell is the D's
  right cell, whose stray mouth tile carried the apex ink this predicate was
  silently gating) must carry ink in their apex row - the defect class users
  re-reported three times, when pass 80's speck clear nibble-cleared the apex rows
  inside patches/gfx_labels.tsv.
- options_data_d: tools/routes/options.txt at f5900. The D of ERASE DATA is one
  8 px cell (x119-126). Pass 80's typeset left the mouth/A tile stamped inside
  it (wedge ink x121-126, y56-61) while the top bar (x119-124, y53-54) stayed;
  pass 125 zeroes that stage row (gfx_labels.tsv 3942660) and pass 127 refills it
  with the D's stem tile so the right stem (x125-126) renders. The gate: D top-bar
  ink present, right-stem ink present, no wedge ink in the D interior (x121-124).
- options_rename_tick: tools/routes/options.txt at f5900. A stray dark tick right of the
  RENAME word (bar y23 x112-118, diagonal x119-122 y25-26) was leftover ink of the JP
  label 名前変更's last glyph, which spans cells past the EN word's right edge; pass 128
  zeroes the three stage rows carrying it (gfx_labels.tsv 3942404/3943428/3943460) and the
  BG2 grid shows through. The gate: zero dark px in TICK_BOX - red pre, green post.
- speaker_cyan: tools/routes/match_setup.txt at f8100 (the salon welcome line,
  "Ishikawa"). The speaker-name band must be cyan: low R, high G, high B - the JP
  accent. The name glyphs come from a second dialog bank (entries 8/9 of the
  0x067558/0x067578/0x067598/0x0FFD84 copies), not the frame entries pass 116
  repainted; pass 124 repainted them yellow and gfx_dlgnames.tsv carried those
  rows, but the 2026-12-13 revert-from-yellow dropped them, so the name ships at
  its JP cyan again and this predicate checks cyan.
- The tutorial classroom (story-locked, no key route) was the residual: its label span fell
  back to the body entry because the v0.3 text fused the label token with the body quote;
  pass 126 re-split the token in text/script.tsv (docs/re/graphics.md "Speaker-name accent").
- classroom_speaker_colored: state-derived (work/qa/states/hw3_y.ss, from
  build/hikaru_white_3.ss0 via tools/sspal.py + the pass-124 bank patch), route
  classroom_speaker.txt at f12600 - the 'To beginners' classroom line. The name box must
  carry accent ink (cyan under the lesson-panel override bank, yellow in a raw-bank scene):
  red on the unpatched build, green on pass 126's script fix. SKIPs without the state.

CLI: python3 -X utf8 tools/screencheck.py ROM --check NAME[,NAME...] (default all);
exit 0 when every selected predicate passes, 1 otherwise; one line per predicate.
"""
from __future__ import annotations

import argparse
import os
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
sys.path.insert(0, os.path.join(TOOLS, "shared", "tools"))
from inkcheck import ink_from_shot  # noqa: E402  (ink extraction, not reinvented here)

# the three A cells of ERASE DATA / DATA, apex rows y53-55 (pass 129: the old
# y56 boxes gated the legs' top row, blind to the clipped apex users re-reported;
# the verdict now demands ink in the apex's centre columns x0+2..x0+5)
APEX_CELLS = ((80, 53, 8, 3), (127, 53, 8, 3), (145, 53, 8, 3))
# D of ERASE DATA (x119-126): top bar row, the wedge box on the D interior (the
# stray mouth's left/top block, pass 125), and the right stem pass 127 restores.
# The mouth top bar and the stem share column x125, so the wedge box stops at x124
# and the stem gets its own box - the re-point the old comment here anticipated.
D_TOPBAR_BOX = (119, 53, 6, 2)
WEDGE_BOX = (121, 56, 4, 6)
RIGHTSTEM_BOX = (125, 56, 2, 6)
# right of the RENAME word (pass 128): the leftover JP glyph tick's box must stay
# clean; x starts at 118 because the E's middle arm (x112-117) is legitimate ink
# and the old box counted its tip as the tick (pass 129 re-box after the arm row restore)
TICK_BOX = (118, 23, 10, 9)
# speaker-name band inside the salon dialog box, below the yellow top border stripe
NAME_BOX = (6, 106, 60, 16)
# classroom label band (the 'To beginners' line's accent name at f12600)
CLASSROOM_NAME_BOX = (6, 108, 40, 15)


def apex_verdict(img):
    """(ok, detail): each A cell's apex centre must carry dark ink on the light plate."""
    counts = [sum(1 for (x, y) in ink_from_shot(img, box, "dark")
                  if y == box[1] and box[0] + 2 <= x <= box[0] + 5)
              for box in APEX_CELLS]
    return all(counts), "apex ink px per cell: %s" % counts


def data_d_verdict(img):
    """(ok, detail): D top bar and right stem must carry ink, D interior stay clean."""
    topbar = sum(1 for _ in ink_from_shot(img, D_TOPBAR_BOX, "dark"))
    wedge = sum(1 for _ in ink_from_shot(img, WEDGE_BOX, "dark"))
    rstem = sum(1 for _ in ink_from_shot(img, RIGHTSTEM_BOX, "dark"))
    detail = "wedge px: %d, D top-bar px: %d, right-stem px: %d" % (wedge, topbar, rstem)
    return wedge == 0 and topbar > 0 and rstem > 0, detail


def rename_tick_verdict(img):
    """(ok, detail): no dark ink may survive right of the RENAME word (pass 128)."""
    n = sum(1 for _ in ink_from_shot(img, TICK_BOX, "dark"))
    return n == 0, "rename-tick dark px: %d" % n


def is_yellow(p):
    return p[0] > 180 and p[1] > 180 and p[2] < 120


def is_cyan(p):
    return p[0] < 120 and p[1] > 150 and p[2] > 150


def speaker_cyan_verdict(img):
    """(ok, detail): the speaker-name pixels must be cyan (the JP accent)."""
    px = img.convert("RGB").load()
    bx, by, bw, bh = NAME_BOX
    n = sum(1 for y in range(by, by + bh) for x in range(bx, bx + bw) if is_cyan(px[x, y]))
    return n > 0, "cyan name px: %d" % n


def classroom_speaker_verdict(img):
    """(ok, detail): the classroom label span must carry accent ink (cyan or yellow)."""
    n = 0
    x, y, w, h = CLASSROOM_NAME_BOX
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            r, g, b = img.getpixel((xx, yy))
            if (r < 120 and g > 150 and b > 150) or is_yellow((r, g, b)):
                n += 1
    return n >= 100, "accent name px: %d" % n


# name -> (route under tools/routes, shot frame, verdict fn, sampled boxes[, state])
PREDICATES = {
    "options_apex": ("options.txt", 5900, apex_verdict, APEX_CELLS),
    "options_data_d": ("options.txt", 5900, data_d_verdict,
                       (WEDGE_BOX, D_TOPBAR_BOX, RIGHTSTEM_BOX)),
    "options_rename_tick": ("options.txt", 5900, rename_tick_verdict, (TICK_BOX,)),
    "speaker_cyan": ("match_setup.txt", 8100, speaker_cyan_verdict, [NAME_BOX]),
    "classroom_speaker_colored": ("classroom_speaker.txt", 12600, classroom_speaker_verdict,
                                  [CLASSROOM_NAME_BOX], "work/qa/states/hw3_y.ss"),
}


def shoot(rom, name):
    """One frame of PREDICATE[name]'s route, warped into its state if it has one."""
    route, frame, _, _ = PREDICATES[name][:4]
    state = PREDICATES[name][4] if len(PREDICATES[name]) > 4 else None
    from mgba_run import Session, plan_of  # the shim re-exec must not fire on a plain import
    return next(Session(rom, plan_of(os.path.join(TOOLS, "routes", route)),
                        state=state).run([frame])).image


def main(argv=None):
    ap = argparse.ArgumentParser(description="pixel predicates on routed screens")
    ap.add_argument("rom")
    ap.add_argument("--check", help="comma list of predicate names (default all)")
    a = ap.parse_args(argv)
    names = a.check.split(",") if a.check else list(PREDICATES)
    unknown = [n for n in names if n not in PREDICATES]
    if unknown:
        ap.error("unknown predicate(s): %s (have: %s)" % (",".join(unknown), ",".join(PREDICATES)))
    ok_all = True
    for name in names:
        spec = PREDICATES[name]
        _, _, check, boxes = spec[:4]
        if len(spec) > 4 and not os.path.exists(spec[4]):
            print("%-14s SKIP (needs %s)" % (name, spec[4]))
            continue
        ok, detail = check(shoot(a.rom, name))
        ok_all = ok and ok_all
        print("%-14s %s boxes=%s %s" % (name, "PASS" if ok else "FAIL", boxes, detail))
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())