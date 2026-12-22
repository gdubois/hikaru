#!/usr/bin/env python3
"""The one emulator-session seam over the shared mGBA bindings: route -> per-step
frames, window -> sweep, state -> warp, plus the ONE per-step capture hook every
runner and the qa_shots battery ride.

    from session import Session, capture_shot, plan_of
    run = Session("rom/Hikaru no Go (Japan).gba", plan_of("tools/routes/boot.txt"))
    for frame in run.run([360, 420, 540]):
        capture_shot(frame.image, "rom/Hikaru no Go (Japan).gba", frame.number, out)

Drive modes, one interface:
  route   Session(rom, plan)             cold boot; frames count from f0
  window  the sweep's use - one cold boot per patched ROM image, one capture
          (mgba_sweep re-boots per window; a Session is per-boot)
  state   Session(rom, plan, state=PATH) warp into an .ss0; frames then count from
          the state load (mgba_warp)

The per-step capture hook: run(..., on_step=fn) calls fn(frame) after every frame
(1-based); returning True from it requests a stop, honoured at the next span
boundary and per frame in the fill tail - mgba_run's --find signature is one such
hook. Shots leave run() as Frames in increasing frame order. A rider that passes
on_step runs the whole route (mgba_run's --frames semantics); a Frame-only rider
stops after the last shot. fill=True adds the idle-frame tail up to stop.

PNG naming is the one rule too: shot_path/capture_shot are the only place a frame
file gets its name; mgba_run's --shot writes through capture_shot and qa_shots
renames through shot_path, so a hand-rolled step-shot loop rides the same contract.

`import session` never touches mGBA: the bindings load lazily inside Session (the
mgba_env ensure_env re-exec must not fire on a plain import, and Windows clones
have no shim to preload), so fake-core tests run everywhere. The route grammar
(KEYS/plan_of) is mgba_env's copy for the same reason - one rule, two homes: the
submodule stays push-gated, this pass lives in the main repo.
"""
from __future__ import annotations

import os
from collections.abc import Callable, Iterator, Sequence
from typing import TYPE_CHECKING, NamedTuple

import _boot  # noqa: F401  (the one reach: tools/shared/tools on sys.path for mgba_env)

if TYPE_CHECKING:  # annotation only; the bindings are a runtime need, not an import-time one
    from PIL import Image

# mGBA's KEY_* are bit indices, not masks: shift before OR-ing. mgba_env's copy,
# moved whole - the route grammar the drivers below consume.
KEYS = {
    "a": "KEY_A", "b": "KEY_B", "select": "KEY_SELECT", "start": "KEY_START",
    "right": "KEY_RIGHT", "left": "KEY_LEFT", "up": "KEY_UP", "down": "KEY_DOWN",
    "l": "KEY_L", "r": "KEY_R",
}


def plan_of(path):
    """Route lines "<frames> <keys>" -> [(span, keys)]."""
    out = []
    for line in open(path):
        parts = line.split()
        if len(parts) >= 2 and not line.startswith("#"):
            out.append((int(parts[0]), parts[1]))
    return out


class Frame(NamedTuple):
    """One captured frame: the screenshot plus the memory read with it."""

    number: int
    image: Image.Image
    memory: dict[str, bytes]


def shot_path(rom: str, frame: int, out: str) -> str:
    """The one frame-PNG name: <sanitized-rom-basename>_f<frame:06d>.png under OUT."""
    tag = "".join(c if c.isalnum() else "_" for c in os.path.basename(rom))
    return os.path.join(out, "%s_f%06d.png" % (tag, frame))


def capture_shot(image, rom: str, frame: int, out: str) -> str:
    """Write IMAGE under shot_path's one name; returns the path written."""
    os.makedirs(out, exist_ok=True)
    path = shot_path(rom, frame, out)
    image.save(path)
    return path


def _load_core(rom: str):
    """The mGBA core for ROM, after the ensure_env re-exec seam (mgba_env)."""
    from mgba_env import ensure_env  # lazy: the LD_PRELOAD re-exec must not fire on a plain import
    ensure_env()
    from mgba import log as _log
    _log.silence()  # the HLE BIOS logs one line per SWI; 8000 lines per run
    import mgba.core
    core = mgba.core.load_path(rom)
    if core is None:
        raise RuntimeError(f"mGBA could not load {rom}")
    return core


def _image_factory():
    """The video-buffer frame factory (lazy for the same reason as _load_core)."""
    from mgba.image import Image
    return Image


class Session:
    """One cold boot of a ROM, driven by a key route, screenshotted on demand.

    Cold boot is the reliable view for ROM-edit experiments: the game stages code and
    art into RAM at boot, so a save-state run can hide gfx edits (docs/re/graphics.md).
    Save states are the other direction: STATE warps straight into a mid-game screen no
    key route reaches (save_states/*.ss0), and frames then count from the state load.

    CORE injects a fake mGBA core (the tests' mechanics harness); by default the core
    comes from mgba.core.load_path(ROM) after ensure_env.
    """

    def __init__(self, rom: str, plan: Sequence[tuple[int, str]] = (),
                 state: str | None = None, core=None, sav: str | None = None) -> None:
        """Load ROM with route PLAN; STATE is an mGBA .ss0 to warp into, if given.

        SAV is an SRAM image loaded into the core before the run (read-only:
        the session never writes it back, so a seeded save stays pristine).
        Raises:
            RuntimeError: if mGBA cannot load the ROM.
        """
        self.core = _load_core(rom) if core is None else core
        self.plan = list(plan)
        self.state = state
        self.sav = sav

    def run(self, shots: Sequence[int] = (), regions: Sequence[str] = (),
            stop: int | None = None, on_step: Callable[[int], bool | None] | None = None,
            fill: bool = False) -> Iterator[Frame]:
        """Yield each frame in SHOTS after PLAN, with whole REGIONS read alongside.

        Args:
            shots: frame numbers to screenshot, counted from the boot or state load.
            regions: mGBA memory region names (vram, palette, oam, wram, iwram).
            stop: cap on frames run; the route's own spans bound the run if None.
            on_step: the per-step capture hook - called with the 1-based frame number
                after every frame; returning True requests a stop (mgba_run --find).
            fill: run the idle-frame tail up to STOP after the route's end (mgba_run
                --frames); ignored without STOP.

        Yields:
            Frame for every requested shot, in increasing frame order. A rider that
            passes on_step runs to the route's end (or STOP); without one the run
            stops after the last shot.

        Raises:
            RuntimeError: if STATE is not an mGBA state for this ROM.
        """
        left = sorted(set(shots))
        # The two old boot paths in one body: Frame riders (the old Session.run) always
        # bound the software renderer; mgba_run's CLI loop bound it only when shots
        # exist - the no-shot simulation must stay byte-identical (test_mgba_state).
        if on_step is None or left:
            fb = _image_factory()(*self.core.desired_video_dimensions())
            self.core.set_video_buffer(fb)
            self.core.reset()  # the software renderer binds to the core at reset
        if self.sav:
            for i, b in enumerate(open(self.sav, "rb").read()):
                self.core.memory.sram.u8[i] = b
        if self.state:
            with open(self.state, "rb") as handle:
                if not self.core.load_raw_state(handle.read()):
                    raise RuntimeError(f"{self.state} is not an mGBA state for this ROM")
        frame = 0
        hit = False
        for span, keys in self.plan:
            if hit or (stop is not None and frame >= stop):
                break
            mask = self.mask(keys)
            for _ in range(span):
                if stop is not None and frame >= stop:
                    break
                self.core.set_keys(raw=mask)
                self.core.run_frame()
                frame += 1
                if on_step is not None and on_step(frame) is True:
                    hit = True
                if frame in left:
                    left.remove(frame)
                    yield Frame(frame, fb.to_pil().convert("RGB"), self.memory(regions))
                    if on_step is None and not left:
                        return
            self.core.set_keys(raw=0)
        if fill and stop is not None:
            while frame < stop and not hit:
                self.core.set_keys(raw=0)
                self.core.run_frame()
                frame += 1
                if on_step is not None and on_step(frame) is True:
                    hit = True
                if frame in left:
                    left.remove(frame)
                    yield Frame(frame, fb.to_pil().convert("RGB"), self.memory(regions))

    def memory(self, regions: Sequence[str]) -> dict[str, bytes]:
        """Read whole memory regions by name (vram, palette, oam, wram, iwram, vramfull)."""
        return {name: region_bytes(self.core, name) for name in regions}

    def save_state(self, path: str) -> None:
        """Write the current core state; Session(..., state=PATH) warps back into it.

        States freeze RAM, not the ROM: regenerate them after any code, font or gfx
        edit, or they replay the old build's memory against the new ROM.
        """
        state = self.core.save_raw_state()
        if state is None:
            raise RuntimeError("mGBA could not save a state for this core")
        with open(path, "wb") as handle:
            handle.write(bytes(state))

    def mask(self, keys: str) -> int:
        """Route key names ("a|start") -> mGBA key bitmask ("-" and unknown = none)."""
        mask = 0
        for key in keys.split("|"):
            if key in KEYS:
                mask |= 1 << getattr(self.core, KEYS[key])  # KEY_* are bit indices
        return mask


def run_route(core, plan: Sequence[tuple[int, str]], *, stop: int | None = None,
              on_frame: Callable[[int], None] | None = None) -> int:
    """Run CORE through route PLAN ([(span, keys)], from plan_of), frame by frame.

    ON_FRAME(FRAME), if given, runs before each frame; STOP caps the total frames run.
    This is the plan loop the gfx watchpoint probes share - their arming hooks and
    per-frame work hang off ON_FRAME. Returns the number of frames run.
    """
    frame = 0
    for span, keys in plan:
        if stop is not None and frame >= stop:
            break
        mask = 0
        for k in keys.split("|"):
            if k in KEYS:
                mask |= 1 << getattr(core, KEYS[k])
        for _ in range(span):
            if stop is not None and frame >= stop:
                break
            if on_frame is not None:
                on_frame(frame)
            core.set_keys(raw=mask)
            core.run_frame()
            frame += 1
        core.set_keys(raw=0)
    return frame


def region_bytes(core, name: str) -> bytes:
    """Whole region buffer. `vramfull` is mGBA's 0x20000-byte VRAM image: the GBA's BG
    screen maps live at 0x1C000+ in it and `core.memory.vram` (0x18000) misses them."""
    if name == "vramfull":
        from mgba._pylib import ffi  # lazy: the vendored bindings are a WSL-only runtime
        return bytes(bytearray(ffi.buffer(core._native.video.vram, 0x20000)))
    region = getattr(core.memory, name)
    # region.u8[0:] stops one byte short of region.size in this libmgba, so `--dump palette:0:1024`
    # wrote 1023 bytes and every tool reading it as u16 pairs died on an odd buffer.
    return bytes(bytearray(region.u8[0:region.size]))
