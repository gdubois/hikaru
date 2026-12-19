"""Stitch a numbered PNG sequence into a small mp4 for LLM-vision temporal review.

Still shots prove a frame exists; motion proves it behaves (marquee scroll, caret
blink, panel transition, garble-at-settle). The vision gate reads this clip on every
screen that ever had a defect flagged against it - the rule lives in docs/status.md.

Frames are taken in filename sort order, which is frame order for the sequence
names mgba_run writes (<stem>_f000060.png). A gap in the numbers is kept as one
frame: the clip shows what was captured, never what was inferred.

    python3 tools/vision_clip.py "work/qa/clip/shot_*_f*.png" --out work/qa/clip.mp4 --fps 20

Requires imageio + imageio-ffmpeg (pip install imageio imageio-ffmpeg); the bundled
ffmpeg writes H.264 so the reader's own decoder never touches the GBA's palette.
"""
import argparse
import glob
import os
import re
import sys

import imageio.v2 as iio


FRAME_RE = re.compile(r"_f(\d+)\.png$", re.IGNORECASE)


def frame_numbers(paths):
    """The embedded frame number of each path, or None for names without _fN.png."""
    out = []
    for p in paths:
        m = FRAME_RE.search(os.path.basename(p))
        out.append(int(m.group(1)) if m else None)
    return out


def stitch(paths, out_path, fps=20):
    """Write the PNG sequence (sorted by name) to out_path; returns the frame count."""
    if not paths:
        raise SystemExit("vision_clip: no frames matched")
    nums = frame_numbers(paths)
    if any(n is None for n in nums):
        bad = [p for p, n in zip(paths, nums) if n is None]
        raise SystemExit("vision_clip: frames without _fN.png name: %s" % bad[:3])
    order = sorted(range(len(paths)), key=lambda i: (nums[i], paths[i]))
    paths = [paths[i] for i in order]
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    writer = iio.get_writer(out_path, fps=fps, codec="libx264", quality=8,
                            macro_block_size=1)
    try:
        for p in paths:
            writer.append_data(iio.imread(p))
    finally:
        writer.close()
    return len(paths)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("shots", help="glob or directory of _fN.png sequence frames")
    ap.add_argument("--out", required=True, help="mp4 to write")
    ap.add_argument("--fps", type=int, default=20)
    a = ap.parse_args()
    paths = sorted(glob.glob(a.shots)) if os.path.isdir(a.shots) is False else \
        sorted(glob.glob(os.path.join(a.shots, "*.png")))
    n = stitch(paths, a.out, a.fps)
    print("stitched %d frames -> %s (%.1fs at %d fps)" % (n, a.out, n / a.fps, a.fps))
    return 0


if __name__ == "__main__":
    sys.exit(main())