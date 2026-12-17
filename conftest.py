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