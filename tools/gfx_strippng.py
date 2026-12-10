#!/usr/bin/env python3
"""Shim - the implementation lives in the shared package: tools/shared/tools/gfx_strippng.py
(kept here so `tools/gfx_strippng.py` call sites keep working; the submodule holds the code
and its documentation). The shim only supplies this repo's painter search path and the
default painter name; the shared tool itself takes --painter as a required argument."""
import importlib.util as _u
import os
import sys

_TOOLS = os.path.dirname(os.path.abspath(__file__))
_P = os.path.join(_TOOLS, "shared", "tools", "gfx_strippng.py")
_s = _u.spec_from_file_location("shared_gfx_strippng", _P)
_m = _u.module_from_spec(_s)
_s.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_m).items() if not k.startswith("__")})

if __name__ == "__main__" and hasattr(_m, "main"):
    sys.path.insert(0, _TOOLS)
    if "--painter" not in sys.argv:
        sys.argv += ["--painter", "gfx_bubbles"]
    _m.main()