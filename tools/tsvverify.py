#!/usr/bin/env python3
"""Shim - the implementation lives in the shared package: tools/shared/tools/tsvverify.py
(kept here so `tools/tsvverify.py` call sites keep working; the submodule holds the code,
its tests and its documentation). The shim only pins this repo's base ROM, which the
shared tool takes as --base / TSVVERIFY_BASE instead of hard-coding."""
import importlib.util as _u
import os

_TOOLS = os.path.dirname(os.path.abspath(__file__))
_P = os.path.join(_TOOLS, "shared", "tools", "tsvverify.py")
_s = _u.spec_from_file_location("shared_tsvverify", _P)
_m = _u.module_from_spec(_s)
_s.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_m).items() if not k.startswith("__")})

if __name__ == "__main__" and hasattr(_m, "main"):
    os.environ.setdefault("TSVVERIFY_BASE",
                          os.path.join(os.path.dirname(_TOOLS), "rom",
                                       "Hikaru no Go (Japan).gba"))
    _m.main()