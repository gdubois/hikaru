#!/usr/bin/env python3
"""Repo check: the pytest suite, which carries the text/graphic table lints.
Runs from anywhere; used by tools/hooks/pre-commit.
Gate tool: repo-shaped (this repo's pytest suite and hooks), stays by design."""
import importlib.util
import subprocess, sys, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PAR = ["-n", "auto"] if importlib.util.find_spec("xdist") else []
steps = [[sys.executable, "-m", "pytest", "-q", *_PAR]]
failed = []
for s in steps:
    if subprocess.run(s, cwd=ROOT).returncode:
        failed.append(" ".join(s[1:]))
sys.exit(1 if failed else 0)
