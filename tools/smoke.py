#!/usr/bin/env python3
"""Boot a ROM in Mesen and smoke-test it: the skill's emu.py with this repo's environment filled in.

    python3 tools/smoke.py [ROM]      # default build/Hikaru no Go (English).gba

Mesen needs `DOTNET_ROOT` to point at the vendored runtime (tools/dotnet) or it dies on startup;
this sets it, so the requirement cannot be forgotten per call.

The capture loop here is Mesen's - the skill's emu.py drives its own step loop - so the mGBA
Session hook has no purchase without swapping emulators, which would change the on-disk shots.
What this file owns is the invocation contract below: RUN injects the subprocess seam the tests
pin (emu.py path, --out work/qa/smoke, --route boot.txt, --smoke, cwd, DOTNET_ROOT).
"""
import os
import subprocess
import sys

import _boot  # noqa: F401
from skill import SCRIPTS  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT = os.path.join(ROOT, "build", "Hikaru no Go (English).gba")
OUT = os.path.join(ROOT, "work", "qa", "smoke")
ROUTE = os.path.join(ROOT, "tools", "routes", "boot.txt")


def smoke(rom=DEFAULT, run=subprocess.run):
    """Boot ROM in Mesen through the skill's emu.py; returns its exit code."""
    dotnet = os.path.join(ROOT, "tools", "dotnet")
    env = dict(os.environ, DOTNET_ROOT=dotnet) if os.path.isdir(dotnet) else os.environ
    return run([sys.executable, os.path.join(SCRIPTS, "emu.py"), rom,
                "--out", OUT, "--route", ROUTE, "--smoke"],
               cwd=ROOT, env=env).returncode


if __name__ == "__main__":
    rom = next((a for a in sys.argv[1:] if not a.startswith("-")), DEFAULT)
    sys.exit(smoke(rom))
