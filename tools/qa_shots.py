#!/usr/bin/env python3
"""Drawn-text gate: shot every tour screen on the base JP ROM and the English
build, and report which screens our patches change at all. `jp_left.py` can only see
text in the text tables, so a screen whose two shots are identical still hides
Japanese drawn art - read the shot in that case.

Screen/route/frames come from `qa_tour.SCREENS` (the stable frames proven by the
contact-sheet tour), so both ROMs are always shot on the same real screen.

    python3 tools/qa_shots.py                    # every tour screen
    python3 tools/qa_shots.py options archive    # a few by screen name
"""
import concurrent.futures
import hashlib
import os
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image

import _boot  # noqa: F401
from session import shot_path  # noqa: E402  (the one frame-PNG naming rule)
import shotpair  # noqa: E402

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS)
JP = os.path.join(ROOT, "rom", "Hikaru no Go (Japan).gba")
EN = os.path.join(ROOT, "build", "Hikaru no Go (English).gba")
OUT = os.path.join(ROOT, "work", "qa", "shots")
KANA = os.path.join(TOOLS, "qa_kana.tsv")


def sha1(path):
    return hashlib.sha1(open(path, "rb").read()).hexdigest()


def shot(rom, route, f, out, tmp, run=subprocess.run, sav=None):
    """Cold-boot ROM to frame F through mgba_run.py and rename its shot to OUT.

    RUN injects the subprocess seam the tests pin; the rename rides session.shot_path,
    the one naming rule mgba_run's --shot writes under. SAV is a seeded SRAM image:
    copied into TMP first, because mgba_run writes the save back and concurrent
    JP/EN jobs must never share the seed file.
    """
    env = dict(os.environ, LD_PRELOAD=os.path.join(TOOLS, "mgba-build", "mgba-shim.so"))
    cmd = [sys.executable, os.path.join(TOOLS, "mgba_run.py"), rom,
           "--route", route, "--frames", str(f + 1), "--shot", str(f),
           "--shot-out", tmp]
    if sav:
        job_sav = os.path.join(tmp, "seed.sav")
        shutil.copyfile(sav, job_sav)
        cmd += ["--sav", job_sav]
    run(cmd, check=True, env=env, stdout=subprocess.DEVNULL)
    os.replace(shot_path(rom, f, tmp), out)


def main():
    from qa_tour import SAVS, tour  # noqa: E402  (deferred: qa_tour reaches mgba_run, whose
    # shim re-exec must not fire on a plain import; the battery rides mgba_run.py as
    # a subprocess anyway, so the capture loop stays out of this process)
    os.makedirs(OUT, exist_ok=True)
    start = {rom: sha1(rom) for rom in (JP, EN)}
    print("ROM sha1  jp %s\n          en %s" % (start[JP], start[EN]))
    screens = list(tour(sys.argv[1:] or None))
    # Every shot is an independent cold mgba run; the emulator is the wall clock, so run
    # them side by side. Each job gets its own temp dir: mgba_run names the frame file from
    # the ROM and frame only, and two screens can share a frame (record_games/details both
    # end at 10400), so a shared OUT would have two jobs racing on one path.
    jobs = []
    for name, route, shots in screens:
        for rom in (JP, EN):
            tmp = os.path.join(OUT, "tmp_%s_%s" % (name, "jp" if rom is JP else "en"))
            os.makedirs(tmp, exist_ok=True)
            jobs.append((rom, route, shots[-1],
                         os.path.join(OUT, name + ("_jp.png" if rom is JP else "_en.png")), tmp,
                         SAVS.get(name)))
    with concurrent.futures.ThreadPoolExecutor(min(8, os.cpu_count() or 4)) as ex:
        list(ex.map(lambda j: shot(j[0], j[1], j[2], j[3], j[4], sav=j[5]), jobs))
    for name, route, shots in screens:
        f = shots[-1]
        a, b = os.path.join(OUT, name + "_jp.png"), os.path.join(OUT, name + "_en.png")
        n = int((np.asarray(Image.open(a)) != np.asarray(Image.open(b))).any(axis=2).sum())
        extra = ""
        if n:  # adjudication pair: JP left, EN right, whole screen at x3
            pair = os.path.join(OUT, name + "_pair.png")
            shotpair.pair(a, b, pair, None, 3)
            extra = "  pair " + pair
        print("%-11s f=%-6d %s  %s%s" % (name, f,
                                         "DIFF %6d px" % n if n else "SAME      ", b, extra))
    # A rebuild under a running battery mixes two images into one set of rows: the counts then
    # look plausible and nobody notices. Fail loudly instead.
    for rom, s in start.items():
        if sha1(rom) != s:
            sys.exit("%s changed mid-run (%s -> %s): these rows mix two images, re-run"
                     % (rom, s[:12], sha1(rom)[:12]))
    side = EN + ".sha1"
    if os.path.exists(side) and open(side).read().strip() != start[EN]:
        sys.exit("%s is not the image build.py recorded in %s (%s): rebuild before reading "
                 "these rows" % (EN, side, open(side).read().strip()[:12]))
    # Drawn JP text is a build bug, not a pixel-diff story: hunt the kana ink in the EN shots
    # this battery just wrote (pass 89). The SJIS-labelled panel-kana windows (mapA) are the
    # signal - the shape pools collide with Latin/chrome tiles, so they stay triage tools.
    # Even mapA collides on the EN name-entry keyboard (the templates are 8x8 fragments of
    # 12x12 glyphs), so the gate is the pinned per-shot hit count: a new shot or a changed
    # count fails, same idea as game 2's qa_baseline.tsv.
    hunt = subprocess.run([sys.executable, "-X", "utf8", os.path.join(TOOLS, "kanahunt.py"),
                           "--only", "shot"], capture_output=True, text=True, encoding="utf-8")
    run = dict((ln.split("\t")[1], int(ln.split("\t")[2]))
               for ln in hunt.stdout.splitlines() if ln.startswith("kana\t"))
    if not run:
        sys.exit("the kana hunt printed no counts:\n%s" % hunt.stdout[-500:])
    base = {}
    if os.path.exists(KANA):
        for ln in open(KANA, encoding="utf-8").read().splitlines():
            path, n = ln.split("\t")
            base[path] = int(n)
    if not base:
        open(KANA, "w", encoding="utf-8").write(
            "".join("%s\t%d\n" % kv for kv in sorted(run.items())))
        print("kana: %d shots pinned -> %s" % (len(run), KANA))
    else:
        bad = ["%s %s -> %d" % (p, base.get(p, "new"), run[p])
               for p in sorted(run) if base.get(p) != run[p]]
        bad += ["%s is no longer scanned" % p for p in sorted(base) if p not in run]
        for line in bad:
            print("KANA MISMATCH  %s" % line)
        if bad:
            sys.exit("%d kana-count mismatches vs %s" % (len(bad), KANA))
        print("kana: %d shots, counts match %s" % (len(run), KANA))


if __name__ == "__main__":
    main()
