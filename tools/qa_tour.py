#!/usr/bin/env python3
"""QA tour: cold-boot every route that shows patched art, shot the stable frames,
one contact sheet per screen for the visual-QA reviewers (qa_gate.py).

    python3 tools/qa_tour.py [--rom "build/Hikaru no Go (English).gba"] [--out work/qa/tour]
    python3 tools/qa_tour.py --rom "rom/Hikaru no Go (Japan).gba" --out work/qa/tour_jp

Shot frames are the ones documented in docs/re/graphics.md for each screen; routes that
stale-land on another screen still produce shots, so a reviewer sees it. Run with
LD_PRELOAD=tools/mgba-build/mgba-shim.so.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys

import _boot  # noqa: F401
from skill import SKILL  # noqa: E402
from mgba_run import Session, plan_of  # noqa: E402

# screen -> (route file or save_states/*.ss0, [shot frames])
SCREENS: dict[str, tuple[str, list[int]]] = {
    "boot": ("tools/routes/boot.txt", [150, 500]),      # KONAMI + KCEJ logos, all Latin
    "archive": ("tools/routes/archive.txt", [8300]),    # desk-room flythrough chrome
    "title": ("tools/routes/title.txt", [900, 1200]),
    "modes": ("tools/routes/modes.txt", [9900]),  # also the desk: no route opens the CRT map
    "hub": ("tools/routes/hub_desk.txt", [8300, 10000]),  # desk scene, glove on phone
    "name_entry": ("tools/routes/name_entry.txt", [4000, 6300]),
    "name_warn": ("tools/routes/name_warn.txt", [8400]),  # marquee message B
    "options": ("tools/routes/options.txt", [5300]),
    "crt_record": ("tools/routes/crt_record.txt", [8000, 9500]),  # RECORDS panel
    "record_games": ("tools/routes/record_games.txt", [10400]),   # GAMES list page: panel -> down tap -> A on GAMES (pass 217)
    "record_details": ("tools/routes/record_details_keys.txt", [10400]),
    "match_setup": ("tools/routes/match_setup.txt", [11200]),
    "multiplayer": ("tools/routes/multiplayer.txt", [7970]),
    "freeplay": ("tools/routes/freeplay.txt", [13400, 13850]),
    "match_tabs": ("tools/routes/match_tabs.txt",
                   [15400, 16700, 18000, 19300, 20600, 21900]),
    # The ring's value cells (komi digits, handicap digits, NONE) are not on screen at
    # any frame above, so pad repaints are invisible to the battery - pass 45 shipped 17
    # rows and all 15 screens still read SAME. These are the settled per-value frames
    # proven in pass 43 (work/gfx/p43).
    "komi_values": ("tools/routes/match_komimap.txt", [15540, 18060]),
    "hcap_values": ("tools/routes/match_hcapmap.txt", [22260, 23520]),
    # Pass 47's whole page was invisible to the battery too - no route reached it.
    "beginner_page": ("tools/routes/beg_page.txt", [13000, 13400]),
    # Pass 58's in-match side panel: the `freeplay` row above is the mode's opening
    # screen, not the side panel - the 240-step route is the only thing that puts the
    # plate on screen. The rank-DOWN bubble (pass 56) has no entry because no shipped
    # route reaches its spawn gate; it is proven on a scratch ROM only (issue #1).
    "freeplay_panel": ("tools/routes/freeplay_side.txt", [41000]),
    # Pass 96 coverage: the post-match kifu screen (not-saved list, then the save-present
    # record summary after the kifu-save press) and the terminal screen (kifu summary with
    # the glove on END; no staff-credit roll exists on this cartridge and the power-off
    # marquee past END did not open on any routed tail - pass 96).
    "kifu_saved": ("tools/routes/kifu_saved.txt", [33000, 43500]),
    "credits": ("tools/routes/credits.txt", [46500]),
    # Fix-proof surfaces (user rule 2026-12-18: every fix vision-verified, and the
    # gate must re-read them on every build): the ledger repro routes that proved
    # U1 (7-char live input), U3 (word-edge wraps), U5 (caret pitch). Frames are
    # the ones the pass entries measured (open-bugs.md U5: f5220/f5400; U3: f9500;
    # pass-187 intro: f17800; 7char tail: the last commit lands at 6220).
    "name_entry_7char": ("tools/routes/name_entry_7char.txt", [6600]),
    "name_entry_caret": ("tools/routes/name_entry_caret.txt", [5220, 5400]),
    "dlg_wrap_door": ("tools/routes/repro_door.txt", [9500]),
    # Named speaker dialog (user rule: story dialogs get a vision gate screen): the
    # opponent intro line carries the cyan speaker name + half-width body; frames are
    # the repro_dialog.txt step shots (L1 settled 17390, L2 settled 18400).
    "dlg_speaker": ("tools/routes/repro_dialog.txt", [17390, 18400]),
    "match_intro": ("tools/routes/match_start.txt", [17800]),
    # Story route, School entry (user rule 2026-12-22): town map right, up,
    # A opens the dialog; 600-frame settles so each shot is a full typewriter
    # line. Requires the seeded save (SAVS) - a cold boot lands on RECORDS.
    # f9190 (first line) through f16630 (the 2-player line), one shot per
    # A press; the next node is an interactive tutorial (stone placement).
    "story_school": ("tools/routes/story_school.txt",
                     [9190, 9810, 10430, 11050, 11670, 12290, 12910, 13530,
                      14150, 14770, 15390, 16010, 16630]),
    # Player-name colour (open bug, pass 243): the 1 token in
    # `IIIHikaruI "III1I, welcome.` must draw white like body text, not
    # cyan like the speaker name. Town map right+up+A, seeded save.
    "name_colour": ("tools/routes/name_colour.txt", [9190]),
    # Renderer cave (0x0809FF80, pair 0x8740): the in-match side panel draws
    # the player name through the 0x080276xx renderer, not the expander.
    # Frames are the instrumented-cave first-hit frames (pass 245): a name
    # token blit lands on each, and the panel stays up, so the shot is the
    # settled surface. Player name must read pale white like Akari's.
    "name_panel_dialog": ("tools/routes/repro_dialog.txt", [17891]),
    "name_panel_values": ("tools/routes/match_values.txt", [28033]),
    "name_panel_kifu": ("tools/routes/kifu_saved.txt", [13922]),
}

# Screens whose route only reaches its scene from a seeded SRAM image.
# Loaded read-only (Session never writes it back).
SAVS: dict[str, str] = {"name_colour": "work/qa/tsg/w9p.sav",
                        "story_dialogs": "work/qa/tsg/w9p.sav",
                        "story_school": "work/qa/tsg/w9p.sav"}

Sheet = tuple[str, str, list[int]]  # name, route, shot frames


def tour(only: list[str] | None = None) -> list[Sheet]:
    """Route/shot plan for the tour, restricted to the names in ONLY if given.

    Args:
        only: screen names to keep, or None for every screen in SCREENS.

    Returns:
        (name, route path, shot frames) for each screen to shoot.

    Raises:
        ValueError: if ONLY names a screen that is not in SCREENS.
    """
    if only is None:
        return [(name, route, shots) for name, (route, shots) in SCREENS.items()]
    unknown = sorted(set(only) - set(SCREENS))
    if unknown:
        raise ValueError(f"unknown screen(s): {', '.join(unknown)}")
    return [(name, SCREENS[name][0], SCREENS[name][1]) for name in only]


def sheet(directory: str) -> subprocess.CompletedProcess[str]:
    """Contact-sheet every PNG in DIRECTORY into DIRECTORY/sheet.png."""
    return subprocess.run(
        [sys.executable, os.path.join(SKILL, "scripts", "sheet.py"),
         directory, "--out", os.path.join(directory, "sheet.png"), "--div", "1"],
        capture_output=True, text=True, check=False)


def main() -> int:
    """Shoot every tour screen and build its contact sheet."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--rom", default="build/Hikaru no Go (English).gba")
    ap.add_argument("--out", default="work/qa/tour")
    ap.add_argument("--only", help="comma list of screen names")
    args = ap.parse_args()
    failed = False
    for name, source, shots in tour(args.only.split(",") if args.only else None):
        out = os.path.join(args.out, name)
        os.makedirs(out, exist_ok=True)
        # routes are cold boots and prove the patched art; .ss0 states warp past
        # screens no key route reaches (frames then count from the state load)
        if source.endswith(".ss0"):
            run = Session(args.rom, [(max(shots), "-")], source)
        else:
            run = Session(args.rom, plan_of(source), sav=SAVS.get(name))
        for shot in run.run(shots):
            shot.image.save(os.path.join(out, f"f{shot.number:06d}.png"))
        done = sheet(out)
        print(f"{name:<12} {' '.join(f'f{f}' for f in shots)} "
              f"{done.stdout.strip() or done.stderr.strip()}", flush=True)
        if done.returncode:
            print(f"{name}: sheet.py failed", file=sys.stderr)
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
