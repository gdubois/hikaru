"""build.py's GFX_STAGES tuple, read once - the one stage list.

audit.py and gfx_stagescan.py each carried their own ast-parse of build.py;
this is the single reader both import (the list itself stays in build.py,
where the build applies it).
"""
import ast
import os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def stage_paths():
    """GFX_STAGES verbatim, repo-relative ("patches/..." strings), in apply order."""
    src = open(os.path.join(REPO, "build.py"), encoding="utf-8").read()
    for node in ast.parse(src).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "GFX_STAGES":
            return tuple(ast.literal_eval(node.value))
    raise AssertionError("build.py defines no GFX_STAGES tuple")
