"""mgba_run.py --save-state / --state round trip.

Cold-boot to f600 and snapshot; boot again, warp into the snapshot, run one frame.
The WRAM of that resumed frame must be byte-identical to a cold run's f601 -
the emulator is deterministic, so any state round-trip gap (lost timers, DMA
latches) shows as a diff. Proves the warp actually restores the machine, not
just a plausible screen."""
import importlib.util
import os
import subprocess
import sys

import pytest

try:
    _HAS_MGBA = importlib.util.find_spec("mgba._pylib") is not None
except (ModuleNotFoundError, ImportError):
    # package absent, OR present but the vendored .so fails to load on this
    # host (undefined symbol without the ensure_env loader path): either way
    # the emulator gates skip here and run where the bindings load.
    _HAS_MGBA = False
if not _HAS_MGBA:
    pytest.skip("mGBA python bindings unavailable on this platform "
                "(tools/mgba_run.py needs them; emulator gates run under WSL)",
                allow_module_level=True)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROM = os.path.join(ROOT, "rom", "Hikaru no Go (Japan).gba")
TOOL = os.path.join(ROOT, "tools", "mgba_run.py")


def _run(*args):
    r = subprocess.run([sys.executable, "-X", "utf8", TOOL] + list(args),
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout


def test_state_roundtrip_matches_cold(tmp_path):
    state = str(tmp_path / "f600.state")
    cold = str(tmp_path / "cold.bin")
    warm = str(tmp_path / "warm.bin")
    _run(ROM, "--frames", "600", "--save-state", state)
    _run(ROM, "--frames", "601", "--ramdump", "601:wram=" + cold)
    _run(ROM, "--state", state, "--frames", "1", "--ramdump", "1:wram=" + warm)
    a, b = open(cold, "rb").read(), open(warm, "rb").read()
    assert len(a) == len(b)
    assert a == b, "%d/%d bytes differ" % (sum(x != y for x, y in zip(a, b)), len(a))
