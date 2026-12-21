import time

import _boot  # noqa: F401
from mgba_env import ensure_env  # noqa: E402
ensure_env()
import mgba.core  # noqa: E402
from mgba import log as _log  # noqa: E402

_log.silence()
core = mgba.core.load_path("../build/Hikaru no Go (English).gba")
core.reset()
t0 = time.time()
n = 0
while core.frame_counter < 2:
    core.step()
    n += 1
print("steps for 2 frames:", n, "time", round(time.time() - t0, 2))
print("pc", hex(core.cpu.pc), "fc", core.frame_counter)
