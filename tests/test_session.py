"""The session seam: fake-core mechanics that run everywhere, the emulator-backed
halves (Session cold boots, save-state warps, the sentinel mapper on real art) that
skip without the built ROM (rom/ is gitignored) or the mGBA shim, and the two
capture-loop adapters (qa_shots' rename, smoke's Mesen invocation) pinned against
fake runners - their real loops are the coordinator's to re-verify by running them.
"""
import os
import sys

import numpy as np  # noqa: F401  (the emulator-backed tests read palette pixels)
import pytest

import _boot  # noqa: F401
import session

ROM = "build/Hikaru no Go (English).gba"


def _emulator():
    """(Session, plan_of) over the real bindings, or a clean skip without them."""
    if not (os.path.exists(ROM) and "LD_PRELOAD" in os.environ):
        pytest.skip("needs the built ROM and tools/mgba-build/mgba-shim.so (see tools/mgba_run.py)")
    import mgba_run  # noqa: F401  (the re-export seam; importing it is the reach)
    from session import Session, plan_of
    return Session, plan_of


class FakeCore:
    """Duck-typed mGBA core: records every call the Session drives, in order."""

    KEY_A, KEY_B, KEY_START = 0, 1, 8

    def __init__(self):
        self.calls = []
        self.load_ok = True
        self.save_bytes = b"\x01\x02\x03\x04"

    def desired_video_dimensions(self):
        return (240, 160)

    def set_video_buffer(self, fb):
        self.calls.append(("vbuf", fb))

    def reset(self):
        self.calls.append(("reset",))

    def set_keys(self, raw=0):
        self.calls.append(("keys", raw))

    def run_frame(self):
        self.calls.append(("frame",))

    def load_raw_state(self, data):
        self.calls.append(("load_state", data))
        return self.load_ok

    def save_raw_state(self):
        self.calls.append(("save_state",))
        return self.save_bytes


def _fake_fb(monkeypatch, log=None):
    """Stand in for mgba.image.Image; to_pil() appends to LOG so capture ordering
    interleaves with the on_step hook in one event list."""
    class FakeFB:
        def __init__(self, *dims):
            self.dims = dims

        def to_pil(self):
            if log is not None:
                log.append(("capture",))
            return self

        def convert(self, mode):
            return self

    monkeypatch.setattr(session, "_image_factory", lambda: FakeFB)


def test_step_sequence_matches_the_route_beat_by_beat(monkeypatch):
    """The drive loop: keys per frame from the route mask, the span-end key release,
    and the earliest-shot stop a Frame-only rider gets."""
    _fake_fb(monkeypatch)
    fake = FakeCore()
    s = session.Session("x.gba", [(2, "a"), (3, "-")], core=fake)
    frames = list(s.run([1, 3]))
    assert [f.number for f in frames] == [1, 3]
    assert [c[0] for c in fake.calls] == ["vbuf", "reset",
                                          "keys", "frame", "keys", "frame", "keys",
                                          "keys", "frame"]
    assert [c[1] for c in fake.calls if c[0] == "keys"] == [1, 1, 0, 0]


def test_capture_hook_runs_after_each_frame_and_its_true_stops(monkeypatch):
    """The ONE per-step hook: on_step fires after every frame, the shot capture lands
    between its step calls, and returning True stops the run at the next boundary."""
    log = []
    _fake_fb(monkeypatch, log)
    fake = FakeCore()
    s = session.Session("x.gba", [(2, "-")], core=fake)

    def on_step(frame):
        log.append(("step", frame))
        return frame == 3  # stop request at f3

    frames = list(s.run([2], stop=10, on_step=on_step, fill=True))
    assert log == [("step", 1), ("step", 2), ("capture",), ("step", 3)]
    assert [f.number for f in frames] == [2]
    assert len([c for c in fake.calls if c[0] == "frame"]) == 3


def test_stop_caps_the_run_and_fill_adds_the_idle_tail(monkeypatch):
    """mgba_run's --frames contract: STOP caps the frames run; fill=True runs the
    idle tail past the route's end up to STOP, fill=False is bounded by the route."""
    _fake_fb(monkeypatch)
    fake = FakeCore()
    list(session.Session("x.gba", [(2, "-")], core=fake).run(stop=5, fill=True))
    assert len([c for c in fake.calls if c[0] == "frame"]) == 5
    fake2 = FakeCore()
    list(session.Session("x.gba", [(2, "-")], core=fake2).run(stop=5))
    assert len([c for c in fake2.calls if c[0] == "frame"]) == 2


def test_warp_loads_the_state_once_after_the_video_reset(monkeypatch, tmp_path):
    """The state mode: .ss0 bytes load exactly once, after the video buffer binds and
    the reset - frames then count from the load."""
    _fake_fb(monkeypatch)
    state = tmp_path / "w.ss0"
    state.write_bytes(b"SS0\x00\x01")
    fake = FakeCore()
    s = session.Session("x.gba", [(1, "-")], state=str(state), core=fake)
    frames = list(s.run(shots=[1]))
    assert [c[0] for c in fake.calls[:3]] == ["vbuf", "reset", "load_state"]
    assert fake.calls[2][1] == b"SS0\x00\x01"
    assert [f.number for f in frames] == [1]


def test_warp_failure_names_the_state(monkeypatch, tmp_path):
    _fake_fb(monkeypatch)
    fake = FakeCore()
    fake.load_ok = False
    state = tmp_path / "bad.ss0"
    state.write_bytes(b"junk")
    s = session.Session("x.gba", [(1, "-")], state=str(state), core=fake)
    with pytest.raises(RuntimeError, match="is not an mGBA state for this ROM"):
        list(s.run(shots=[1]))


def test_save_state_writes_the_core_state_bytes(monkeypatch, tmp_path):
    _fake_fb(monkeypatch)
    fake = FakeCore()
    fake.save_bytes = b"\xde\xad\xbe\xef"
    s = session.Session("x.gba", [], core=fake)
    out = tmp_path / "s.ss0"
    s.save_state(str(out))
    assert out.read_bytes() == b"\xde\xad\xbe\xef"
    fake.save_bytes = None
    with pytest.raises(RuntimeError, match="could not save a state"):
        s.save_state(str(tmp_path / "x.ss0"))


def test_shot_path_is_the_one_naming_rule(tmp_path):
    """The one frame-PNG name every runner and the qa_shots rename ride."""
    p = session.shot_path("rom/Hikaru no Go (Japan).gba", 123456, "out")
    assert p == os.path.join("out", "Hikaru_no_Go__Japan__gba_f123456.png")
    from PIL import Image
    img = Image.new("RGB", (2, 2), (0, 255, 0))
    written = session.capture_shot(img, "rom/Hikaru no Go (Japan).gba", 7, str(tmp_path))
    assert written == os.path.join(str(tmp_path), "Hikaru_no_Go__Japan__gba_f000007.png")
    assert Image.open(written).getpixel((0, 0)) == (0, 255, 0)


def test_qa_shots_renames_the_runner_png_under_the_one_naming_rule(tmp_path):
    """qa_shots' capture loop rides mgba_run's --shot contract: the runner writes the
    literal <sanitized-rom>_f<frame:06d>.png under --shot-out and qa_shots renames it.
    The fake writes at the hardcoded literal - if session.shot_path drifts from the
    rule mgba_run ships, the rename dies and the battery row vanishes."""
    import qa_shots
    rom = tmp_path / "Hikaru no Go (Japan).gba"
    rom.write_bytes(b"\0" * 192)
    out = tmp_path / "options_jp.png"
    tmpd = tmp_path / "tmp_options_jp"
    tmpd.mkdir()
    called = []

    def fake_runner(cmd, **kwargs):
        called.append(cmd)
        frame = int(cmd[cmd.index("--shot") + 1])
        shot_dir = cmd[cmd.index("--shot-out") + 1]
        tag = "".join(c if c.isalnum() else "_" for c in os.path.basename(cmd[2]))
        with open(os.path.join(shot_dir, "%s_f%06d.png" % (tag, frame)), "wb") as handle:
            handle.write(b"\x89PNG\r\n\x1a\n")

    qa_shots.shot(str(rom), "tools/routes/options.txt", 9, str(out), str(tmpd),
                  run=fake_runner)
    assert called[0][2] == str(rom)
    assert out.read_bytes() == b"\x89PNG\r\n\x1a\n"
    assert not list(tmpd.iterdir())  # the tmp shot was renamed away


def test_smoke_pins_the_mesen_invocation_and_exit_code():
    """smoke's capture loop is the skill's Mesen emu.py: the adapter pins the
    invocation contract (ROM arg, --out, --route boot.txt, --smoke, cwd, DOTNET_ROOT)
    and passes the exit code through."""
    import smoke

    seen = {}

    def fake_run(argv, **kwargs):
        seen["argv"] = argv
        seen["kwargs"] = kwargs
        return type("Result", (), {"returncode": 3})()

    assert smoke.smoke("some.rom", run=fake_run) == 3
    assert seen["argv"] == [sys.executable, os.path.join(smoke.SCRIPTS, "emu.py"), "some.rom",
                            "--out", os.path.join(smoke.ROOT, "work", "qa", "smoke"),
                            "--route", os.path.join(smoke.ROOT, "tools", "routes", "boot.txt"),
                            "--smoke"]
    assert seen["kwargs"]["cwd"] == smoke.ROOT
    assert ("DOTNET_ROOT" in seen["kwargs"]["env"]) == os.path.isdir(
        os.path.join(smoke.ROOT, "tools", "dotnet"))


def test_mgba_run_reexports_the_session_surface():
    """The route-driven probes import Session/plan_of/KEYS/run_route/region_bytes/ffi
    from mgba_run; the adapter must keep that seam or every probe breaks at import."""
    _emulator()
    import mgba_run
    from mgba._pylib import ffi
    assert mgba_run.Session is session.Session
    assert mgba_run.plan_of is session.plan_of
    assert mgba_run.KEYS == session.KEYS
    assert mgba_run.Frame is session.Frame
    assert mgba_run.run_route is session.run_route
    assert mgba_run.region_bytes is session.region_bytes
    assert mgba_run.shot_path is session.shot_path
    assert mgba_run.capture_shot is session.capture_shot
    assert mgba_run.ffi is ffi
    assert callable(mgba_run.mgba.core.load_path)


def test_cold_boot_reaches_the_options_labels():
    """The option screen boots to a real screen and PAL RAM holds the grey the
    sentinel paint renders as 24,24,24 (5-5-5 BGR value 0x6318)."""
    Session, plan_of = _emulator()
    run = Session(ROM, plan_of("tools/routes/options.txt"))
    frame = next(run.run([5300], ["palette"]))
    colors = {tuple(px) for px in np.asarray(frame.image).reshape(-1, 3)}
    assert len(colors) > 30  # a real screen, not a black or blank one
    assert b"\x18c" in frame.memory["palette"]


def test_sentinel_maps_known_tile_windows_to_screen_boxes():
    """Four windows known (tools/sentinel.py on tools/routes/options.txt) to paint
    the option bars: each must come back inside the bar band, not a screen smear."""
    Session, plan_of = _emulator()
    from sentinel import batches, color_indexes, hits, marks, paint
    windows = [0x3C2060, 0x3C2080, 0x3C20E0, 0x3C2160]
    plan = plan_of("tools/routes/options.txt")
    with open(ROM, "rb") as handle:
        rom = handle.read()
    os.makedirs("work/gfx", exist_ok=True)
    tmp = f"work/gfx/sentinel_test_{os.getpid()}.gba"

    def shoot(data: bytes) -> tuple[np.ndarray, bytes]:
        with open(tmp, "wb") as handle:
            handle.write(data)
        frame = next(Session(tmp, plan).run([5300], ["palette"]))
        return np.asarray(frame.image), frame.memory["palette"]

    base, _ = shoot(rom)
    group = batches(windows)[0]
    shot, palette = shoot(paint(rom, group))
    marked = marks(shot, base, color_indexes(palette))
    got = {hit.offset: hit for hit in hits(group, marked)}
    # Indices 1 and 4 (for 0x3C2060 and 0x3C2160) render as colours the option screen
    # already uses, so those two windows are dropped as ambiguous by design.
    assert set(got) == {0x3C2080, 0x3C20E0}, sorted(got)
    for hit in got.values():
        assert hit.px >= 32, hit
        x0, y0, x1, y1 = hit.box
        # The bar underline is DMA'd at runtime from the ROM record at 0x3C2044
        # (docs/re/underline-blit.md), and these windows sit inside it: painting one
        # colours its static cell AND its underline row, whose documented span is
        # x56-207. The smear guard is the bar band, not a tight 8 px box.
        assert 64 <= y0 < y1 <= 120 and x1 <= 208, hit


def test_save_state_warps_past_the_boot():
    """Loading save_states/free_play_main.ss0 shows the saved screen at once; the same
    frame count from a cold boot is still the boot logo."""
    _emulator()
    from session import Session
    loaded = next(Session(ROM, [(10, "-")], "save_states/free_play_main.ss0").run([10]))
    boot = next(Session(ROM, [(10, "-")]).run([10])).image
    assert np.asarray(loaded.image).tobytes() != np.asarray(boot).tobytes()
    colors = {tuple(px) for px in np.asarray(loaded.image).reshape(-1, 3)}
    assert len(colors) > 30


def test_real_session_drives_a_route_with_the_hook_and_sizes_the_frame():
    """The hook on real bindings: on_step counts every frame to STOP, the shot at
    100 leaves the generator, and the frame is the GBA's 240x160."""
    Session, plan_of = _emulator()
    steps = []

    def on_step(frame):
        steps.append(frame)

    run = Session(ROM, plan_of("tools/routes/boot.txt"))
    frames = list(run.run([100], stop=150, on_step=on_step, fill=True))
    assert steps == list(range(1, 151))
    assert [f.number for f in frames] == [100]
    assert frames[0].image.size == (240, 160)
