"""Root conftest: hand pytest the _boot reach.

conftest.py is the ONE file allowed a hand-rolled sys.path insert: it has to
bootstrap _boot itself before any test module can import it (tests/
test_boot_convention.py's allow-list documents this). Everything after this
line goes through the single reach, exactly like the tools do.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools"))
import _boot  # noqa: F401
# Lua 5.1 callback fixtures (skill tests) read LUA51_DLL at decoration time; point
# it at a local liblua5.1 build when one is present and the caller did not set it.
# (The mGBA shim preload lives in tools/check.py, before pytest starts: pytest's
# fd capture is already active by conftest import, so an execv here inherits a
# dead capture fd and the run exits silently.)
import glob
if not os.environ.get("LUA51_DLL"):
    for _pat in (os.path.expanduser("~/.local/lib/liblua5.1.so*"),
                 "/usr/lib/*/liblua5.1.so*", "/usr/local/lib/liblua5.1.so*"):
        _hits = sorted(glob.glob(_pat))
        if _hits:
            os.environ["LUA51_DLL"] = _hits[0]
            break