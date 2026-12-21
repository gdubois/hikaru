#!/usr/bin/env python3
"""Repo check: the pytest suite, which carries the text/graphic table lints.
Runs from anywhere; used by tools/hooks/pre-commit.
Gate tool: repo-shaped (this repo's pytest suite and hooks), stays by design."""
import glob
import importlib.util
import subprocess, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PAR = ["-n", "auto"] if importlib.util.find_spec("xdist") else []
steps = [[sys.executable, "-m", "pytest", "-q", *_PAR]]
# Preload the vendored mGBA shim and put the bindings on PYTHONPATH before
# pytest starts, so the emulator-backed tests run instead of skipping. This
# must be here, not a conftest execv: pytest's fd capture is already active
# by conftest import and the re-exec'd process inherits a dead capture fd.
env = dict(os.environ)
_shim = os.path.join(ROOT, "tools", "mgba-build", "mgba-shim.so")
if os.path.exists(_shim) and "mgba-shim.so" not in env.get("LD_PRELOAD", ""):
    env["LD_PRELOAD"] = (_shim if not env.get("LD_PRELOAD") else env["LD_PRELOAD"] + ":" + _shim)
    _bind = [p for p in glob.glob(os.path.join(ROOT, "tools", "mgba-build", "python", "lib.*"))
             if os.path.isdir(p)]
    if _bind:
        env["PYTHONPATH"] = os.pathsep.join(_bind + ([env["PYTHONPATH"]] if env.get("PYTHONPATH") else []))
failed = []
for s in steps:
    if subprocess.run(s, cwd=ROOT, env=env).returncode:
        failed.append(" ".join(s[1:]))
sys.exit(1 if failed else 0)
