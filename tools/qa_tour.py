#!/usr/bin/env python3
"""QA tour: cold-boot every route that shows patched art, shot the stable frames,
one contact sheet per screen for the visual-QA reviewers (qa_gate.py).

    python3 tools/qa_tour.py [--rom "build/Hikaru no Go (English).gba"] [--out work/qa/tour]
    python3 tools/qa_tour.py --rom "rom/Hikaru no Go (Japan).gba" --out work/qa/tour_jp   # reference

Shot frames are the ones documented in docs/re/graphics.md for each screen; routes that
stale-land on another screen are recorded as shots, so a human (or reviewer) sees it.
Run with LD_PRELOAD=tools/mgba-build/mgba-shim.so.
"""
import argparse
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mgba_run import capture, plan_of  # noqa: E402

# screen -> (route, [shot frames])
SCREENS = {
    "title": ("tools/routes/title.txt", [900, 1200]),
    "modes": ("tools/routes/modes.txt", [9900]),
    "hub": ("tools/routes/hub_desk.txt", [4500, 6000]),
    "name_entry": ("tools/routes/name_entry.txt", [4000, 6300]),
    "options": ("tools/routes/options.txt", [5300]),
    "freeplay": ("tools/routes/freeplay.txt", [13400, 13850]),
    "match_tabs": ("tools/routes/match_tabs.txt",
                   [15400, 16700, 18000, 19300, 20600, 21900]),
    "archive": ("tools/routes/archive.txt", [8300, 9500]),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rom", default="build/Hikaru no Go (English).gba")
    ap.add_argument("--out", default="work/qa/tour")
    ap.add_argument("--only", help="comma list of screen names")
    a = ap.parse_args()
    want = set(a.only.split(",")) if a.only else None

    for name, (route, shots) in SCREENS.items():
        if want and name not in want:
            continue
        plan = plan_of(route)
        d = os.path.join(a.out, name)
        os.makedirs(d, exist_ok=True)
        for f in shots:
            img = capture(a.rom, f, plan, f)
            img.save(os.path.join(d, "f%06d.png" % f))
        sheet = os.path.join(d, "sheet.png")
        r = subprocess.run([sys.executable, ".agents/skills/translate-retro-game/scripts/"
                            "sheet.py", d, "--out", sheet, "--div", "1"],
                           capture_output=True, text=True)
        print("%-12s %s %s" % (name, " ".join("f%d" % f for f in shots),
                               r.stdout.strip() or r.stderr.strip()), flush=True)


if __name__ == "__main__":
    main()
