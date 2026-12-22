"""The stage registry (tools/stages.py) pinned three ways.

The registry is the one fact - which stage TSVs apply, in which order - that
build.py, gfx_stagescan.py and the shape gate all read. These tests catch the
user-visible bugs it can carry:

  * a reorder or a drop: the stage paints nothing, or paints over bytes an
    earlier stage owns, and no on-screen gate sees it before ship - pinned
    here against the frozen pre-registry tuple;
  * a malformed row (bad path, no provenance, the same stage twice): caught
    by the registry's schema validator.

Plus in-process apply parity: the frozen list and the registry through
build.apply_gfx_stages onto scratch copies of the post-text ROM chain produce
identical bytes. The chain is rebuilt with the text tools themselves under
work/gfx/c3/ (gitignored); build.py itself is never run and build/ is never
written. Skips without the base ROM / v0.3 bps, like the other ROM gates.
"""
import os
import shutil
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import _boot # noqa: F401,E402
import build  # noqa: E402  (the driver module; importing it runs no build)
import stages  # noqa: E402

BASE = os.path.join(ROOT, "rom", "Hikaru no Go (Japan).gba")
TEXT_BPS = os.path.join(ROOT, "patches", "hikago_v0.3_text.bps")
SCRATCH_DIR = os.path.join(ROOT, "work", "gfx", "c3")
SCRATCH = os.path.join(SCRATCH_DIR, "scratch.gba")

# build.py's GFX_STAGES tuple verbatim, captured from the pre-refactor source
# (git show 752c209:build.py). The registry must reproduce it exactly.
FROZEN_ORDER = (
    "patches/gfx_labels.tsv",
    "patches/gfx_platedrop.tsv",
    "patches/gfx_tabs.tsv",
    "patches/gfx_barwords.tsv",
    "patches/gfx_bubbles.tsv",
    "patches/gfx_marquee.tsv",
    "patches/gfx_matchlabels.tsv",
    "patches/gfx_plate.tsv",
    "patches/gfx_link_dialog.tsv",
    "patches/gfx_rankup.tsv",
    "patches/gfx_rankdown.tsv",
    "patches/gfx_begpage.tsv",
    "patches/gfx_popup.tsv",
    "patches/gfx_panel.tsv",
    "patches/gfx_linkmsg.tsv",
    "patches/gfx_linksetup.tsv",
    "patches/gfx_linkstartable.tsv",
    "patches/gfx_linksaved1.tsv",
    "patches/gfx_linksaved2.tsv",
    "patches/gfx_linksaved3.tsv",
    "patches/gfx_linkconn.tsv",
    "patches/gfx_linkfriend.tsv",
    "patches/nameentry_az.tsv",
    "patches/nameentry_keys.tsv",
    "patches/gfx_plategrid.tsv",
    "patches/gfx_gridlines.tsv",
    "patches/gfx_okcenter.tsv",
    "patches/gfx_kifu.tsv",
    "patches/gfx_crossretouch.tsv",
    "patches/gfx_options_underline_hook.tsv",
    "patches/gfx_dlgnames.tsv",
    "patches/gfx_options_pass142.tsv",
    "patches/nameentry_reorder_hook.tsv",
    "patches/nameentry_cap7_hook.tsv",
    "patches/beg_oam_hook.tsv",
    "patches/ring_oam_hook.tsv",
    "patches/nameentry_ascii_hook.tsv",
    "patches/gfx_p205_crush_hook.tsv",
    "patches/caret_u5_hook.tsv",
    "patches/gfx_marker_icons.tsv",
    "patches/gfx_replay_label.tsv",
    "patches/record_hdr.tsv",
    "patches/record_hdr_name_hook.tsv",
    "patches/dlg_width_cave_hook.tsv",
    "patches/name_colour_cave_hook.tsv",
)


def test_registry_reproduces_the_frozen_tuple():
    """A reorder or a drop is the silent bug: the stage paints nothing, or paints
    over bytes an earlier stage owns, and no on-screen gate sees it before ship."""
    assert [s.path for s in stages.STAGES] == list(FROZEN_ORDER)


def test_fold_chain_rows_carry_their_order_constraint():
    """cap7 -> beg -> ring fold over the same word (0x08005E18): the order is
    load-bearing, so the registry must say so, not leave it to a docstring."""
    by_path = {s.path: s for s in stages.STAGES}
    for p in ("patches/nameentry_cap7_hook.tsv", "patches/beg_oam_hook.tsv",
              "patches/ring_oam_hook.tsv"):
        assert by_path[p].constraint, "%s lost its fold-chain constraint" % p


def test_live_registry_passes_schema_validation():
    stages.validate()


@pytest.mark.parametrize("bad,match", [
    pytest.param(stages.STAGES + (stages.Stage("patches/gfx_tabs.tsv", "dup", ""),),
                 r"patches/gfx_tabs\.tsv applies twice", id="duplicate-path"),
    pytest.param(stages.STAGES + (stages.Stage("text/untranslated.tsv", "x", ""),),
                 r"path must be patches/", id="path-outside-patches"),
    pytest.param(stages.STAGES + (stages.Stage("patches/x.txt", "x", ""),),
                 r"path must be patches/", id="path-not-tsv"),
    pytest.param(stages.STAGES + (stages.Stage("patches/x.tsv", "   ", ""),),
                 r"owner/provenance is empty", id="empty-owner"),
    pytest.param(stages.STAGES + (("patches/x.tsv", "owner"),),
                 r"not a Stage", id="two-field-row"),
    pytest.param((), r"registry is empty", id="empty-registry"),
])
def test_malformed_rows_are_rejected(bad, match):
    """Each malformed variant must be refused, and the error must name the row -
    a silent accept ships a stage that applies twice, or nowhere."""
    with pytest.raises(AssertionError, match=match):
        stages.validate(bad)


def _text_chain():
    """Rebuild build.py's pre-gfx chain - base JP + v0.3 bps + extend + the three
    text inserts - into work/gfx/c3/scratch.gba and return its bytes. The gfx
    stages' old hex is post-text-patch, so parity needs the same input the build
    applies to. Mirrors build.main's steps with the tools themselves (relative
    paths, cwd=ROOT); it is not build.py and never writes build/."""
    os.makedirs(SCRATCH_DIR, exist_ok=True)

    def run(*args):
        subprocess.run([sys.executable, "-X", "utf8", *args],
                       check=True, cwd=ROOT, stdout=subprocess.DEVNULL)

    shutil.copyfile(BASE, SCRATCH)
    run("tools/shared/tools/bps.py", "apply", BASE, TEXT_BPS, SCRATCH)
    run("tools/text2.py", "extend", SCRATCH, "0x1000000")
    run("tools/text2.py", "insert", SCRATCH, "text/untranslated.tsv", SCRATCH,
        "--reserve=text/script.tsv,text/compliance.tsv")
    run("tools/text2.py", "insert", SCRATCH, "text/script.tsv", SCRATCH,
        "--pool=0x800000", "--reserve=text/untranslated.tsv,text/compliance.tsv")
    run("tools/text2.py", "insert", SCRATCH, "text/compliance.tsv", SCRATCH,
        "--reserve=text/untranslated.tsv,text/script.tsv")
    return open(SCRATCH, "rb").read()


@pytest.mark.skipif(not (os.path.exists(BASE) and os.path.exists(TEXT_BPS)),
                    reason="base ROM or v0.3 text patch absent")
def test_frozen_and_registry_lists_apply_identically():
    """The apply loop consumes the list it is given, in order: the frozen
    pre-registry tuple and the registry through build.apply_gfx_stages onto
    scratch copies of the post-text chain must produce identical bytes."""
    chain = _text_chain()
    outs = {}
    for name, lst in (("frozen", FROZEN_ORDER), ("registry", stages.stage_paths())):
        rom = bytearray(chain)
        build.apply_gfx_stages(rom, lst)
        outs[name] = bytes(rom)
    # Without this the parity below could pass vacuously: a no-op apply loop
    # makes any two lists "identical".
    assert outs["frozen"] != chain, "the stages painted nothing - the apply loop no-oped"
    assert outs["frozen"] == outs["registry"]