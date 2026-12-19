"""vision_clip stitch must preserve frame order, count and pixels.

A stitcher that drops, repeats or reorders frames makes the vision gate read a clip
that never showed the defect window - the failure mode the clip exists to catch is
the one a silent stitch hides. Decoded frames must equal source frames, in order.
"""
import pytest

imageio = pytest.importorskip("imageio.v2", reason="imageio not installed")

import vision_clip  # via the root conftest's _boot reach (test_boot_convention ruling)


def _seq(tmp_path, n=4):
    """Write n distinct flat-colour PNGs named like mgba_run sequence frames."""
    from PIL import Image
    paths = []
    for i in range(n):
        col = ((i + 1) * 40, (i + 1) * 20, 90)
        p = tmp_path / ("shot_f%06d.png" % (100 + i * 4))
        Image.new("RGB", (64, 48), col).save(p)
        paths.append(str(p))
    return paths


def test_stitch_keeps_count_order_and_pixels(tmp_path):
    paths = _seq(tmp_path)
    # hand the stitcher the frames in reverse name order: it must re-sort by frame
    out = tmp_path / "clip.mp4"
    n = vision_clip.stitch(list(reversed(paths)), str(out), fps=10)
    assert n == 4
    assert out.exists() and out.stat().st_size > 0
    reader = imageio.get_reader(str(out))
    got = [fr for fr in reader]
    reader.close()
    assert len(got) == 4
    srcs = [imageio.imread(p).astype(int) for p in paths]
    for i, fr in enumerate(got):
        a = srcs[i]
        assert fr.shape == a.shape
        # H.264 is lossy: exact equality is not the contract. Order and identity are:
        # every decoded frame must sit closest to its own source, never a neighbour.
        d = [abs(fr.astype(int) - b).mean() for b in srcs]
        assert d.index(min(d)) == i, "frame order/pixels shifted"


def test_stitch_rejects_unnumbered_frames(tmp_path):
    from PIL import Image
    p = tmp_path / "random.png"
    Image.new("RGB", (16, 16)).save(p)
    with pytest.raises(SystemExit):
        vision_clip.stitch([str(p)], str(tmp_path / "x.mp4"))


def test_frame_numbers_parse_sequence_names():
    assert vision_clip.frame_numbers(
        ["a_f000004.png", "b_f000100.png"]) == [4, 100]
    assert vision_clip.frame_numbers(["note.png"]) == [None]