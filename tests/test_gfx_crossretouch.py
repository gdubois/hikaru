"""Pass 110 cross-retouch (patches/gfx_crossretouch.tsv): the options plate's
stepped-plus outline is repainted byte-class-wise (49s and phase-52s inside
the label panel) with the local lattice/face texture; everything else -
labels, lattice, lower panels - must stay byte-identical."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import numpy as np
import gfx_crossretouch as g


def _synthetic():
    idx = np.full((256, 256), 60, np.uint8)
    ys, xs = np.mgrid[0:256, 0:256]
    idx[ys % 18 == g.LATT_Y] = 54                     # lattice rows
    idx[xs % 18 == g.LATT_X] = 53                     # lattice columns
    idx[24:60, 100] = 52                              # cross face column
    idx[24:60, 101] = 49                              # cross lattice column
    idx[150, 190] = 49                                # other art, below window
    return idx


def test_mask_is_the_cross_and_only_the_cross():
    idx = _synthetic()
    mask = g.cross_mask(idx)
    assert set(map(tuple, np.argwhere(mask).tolist())) == \
        {(y, x) for y in range(24, 60) for x in (100, 101)}


def test_retouch_keeps_texture_and_touches_nothing_else():
    idx = _synthetic()
    out, mask, changed = g.retouch(idx)
    assert changed == int(mask.sum())
    assert set(map(tuple, np.argwhere(out != idx).tolist())) == \
        set(map(tuple, np.argwhere(mask).tolist()))
    # the lattice column becomes lattice-class values, the face column copies face
    assert set(out[24:60, 101].tolist()) <= {53}
    assert out[24:60, 100].tolist() == idx[24:60, 99].tolist()
