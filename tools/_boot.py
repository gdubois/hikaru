"""Single boot reach for every tool and test in this repo.

Every tool and test imports this module instead of hand-rolled sys.path inserts
(docs/decisions.md ruling 31 reach). Importing it puts these dirs on the
sys.path[0] side, once each (duplicate-guarded):

  - tools/             (this file's directory: the repo tools and their shims)
  - tools/shared/tools (the gba-re-tools package, submodule tools/shared)

and appends any existing dir matching tools/mgba-build/python/lib.* (the mGBA
python bindings live there under WSL; harmless elsewhere). The root conftest.py
imports this module too, so pytest callers get the same reach; hand-rolled
preambles are banned repo-wide by tests/test_boot_convention.py.
"""
import fnmatch
import os
import sys

_TOOLS = os.path.dirname(os.path.abspath(__file__))
_SHARED = os.path.join(_TOOLS, "shared", "tools")
_BINDINGS = os.path.join(_TOOLS, "mgba-build", "python")


def _reach(path, prepend=True):
    if path in sys.path:
        return
    if prepend:
        sys.path.insert(0, path)
    else:
        sys.path.append(path)


# Shared package dir first, so tools/ ends up ahead of it at sys.path[0].
_reach(_SHARED)
_reach(_TOOLS)
if os.path.isdir(_BINDINGS):
    for _entry in sorted(os.listdir(_BINDINGS)):
        _lib = os.path.join(_BINDINGS, _entry)
        if fnmatch.fnmatch(_entry, "lib.*") and os.path.isdir(_lib):
            _reach(_lib, prepend=False)