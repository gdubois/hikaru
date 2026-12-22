"""The gfx stage registry: which stage TSVs apply, in which order.

One fact, one place. `build.py` applies STAGES in order (`build.apply_gfx_stages`);
`tools/gfx_stagescan.py` scans row spans against this order; `tests/test_stage_shape.py`
gates that every patches/*.tsv is wired here; `tests/test_stages.py` pins the order
against the frozen pre-registry tuple and drives apply parity through build.py.
Nothing parses build.py's source text any more - the registry is the data.

Rows are (path, owner, constraint):
  path        repo-relative stage TSV ("patches/<name>.tsv"), the file the build applies;
  owner       provenance - the painter/builder tool or the pass that produces it;
  constraint  an order constraint where one exists (the cap7->beg->ring fold chain,
              ruling 45's "integration rows last"); "" = nothing beyond its position.

Gates live in the apply loop, not here: every row asserts its old hex still matches
the ROM it applies to (drift) and old/new lengths are equal, and after the last
stage every changed byte must sit inside a declared row's run.

Usage:
    from stages import stage_paths   # tuple of paths, in apply order, validated

The obvious alternative - a tuple literal in build.py that everyone else re-derives
by reading its source - is what this replaces: five holders of one fact (the tuple,
its ast-parse, the shape gate, the scan order, the prose), where a stage edit meant
editing the tuple and trusting every re-derivation to agree.
"""
import re
from collections import namedtuple

Stage = namedtuple("Stage", "path owner constraint")

STAGES = (
    Stage("patches/gfx_labels.tsv",
          "tools/gfx_labelbands.py (passes 80/128)", ""),
    Stage("patches/gfx_platedrop.tsv",
          "tools/gfx_platedrop.py (pass 71)", ""),
    Stage("patches/gfx_tabs.tsv",
          "tools/gfx_tabs.py (pass 13)", ""),
    Stage("patches/gfx_barwords.tsv",
          "tools/gfx_barwords.py (pass 17)", ""),
    Stage("patches/gfx_bubbles.tsv",
          "tools/gfx_bubbles.py (pass 21)", ""),
    Stage("patches/gfx_marquee.tsv",
          "tools/gfx_marquee.py (pass 23)", ""),
    Stage("patches/gfx_matchlabels.tsv",
          "tools/gfx_matchlabels.py (passes 24-26)", ""),
    Stage("patches/gfx_plate.tsv",
          "tools/gfx_plate.py (map tools/plate_map.tsv)", ""),
    Stage("patches/gfx_link_dialog.tsv",
          "tools/gfx_link.py (passes 31/32)", ""),
    Stage("patches/gfx_rankup.tsv",
          "tools/gfx_rankup.py", ""),
    Stage("patches/gfx_rankdown.tsv",
          "tools/gfx_rankdown.py", ""),
    Stage("patches/gfx_begpage.tsv",
          "tools/gfx_begpage.py", ""),
    Stage("patches/gfx_popup.tsv",
          "tools/gfx_popup.py", ""),
    Stage("patches/gfx_panel.tsv",
          "tools/gfx_panel.py", ""),
    Stage("patches/gfx_linkmsg.tsv",
          "pass 61 link dialogs (docs/re/multiplayer.md)", ""),
    Stage("patches/gfx_linksetup.tsv",
          "pass 63b (docs/re/link-records-63b.md)", ""),
    Stage("patches/gfx_linkstartable.tsv",
          "pass 63b (docs/re/link-records-63b.md)", ""),
    Stage("patches/gfx_linksaved1.tsv",
          "pass 63b (docs/re/link-records-63b.md)", ""),
    Stage("patches/gfx_linksaved2.tsv",
          "pass 63b (docs/re/link-records-63b.md)", ""),
    Stage("patches/gfx_linksaved3.tsv",
          "pass 63b (docs/re/link-records-63b.md)", ""),
    Stage("patches/gfx_linkconn.tsv",
          "pass 63a (docs/re/link-records-63a.md)", ""),
    Stage("patches/gfx_linkfriend.tsv",
          "pass 64 (docs/re/link-records-64.md)", ""),
    Stage("patches/nameentry_az.tsv",
          "ruling-36 engine patch, pass 70 (docs/re/name-entry.md)", ""),
    Stage("patches/nameentry_keys.tsv",
          "pass 85 keypad patch (docs/re/name-entry.md)", ""),
    Stage("patches/gfx_plategrid.tsv",
          "tools/gfx_plategrid.py (pass 87)", ""),
    Stage("patches/gfx_gridlines.tsv",
          "tools/gfx_gridlines.py (pass 108)", ""),
    Stage("patches/gfx_okcenter.tsv",
          "pass 89 (docs/passes/pass-89-*)", ""),
    Stage("patches/gfx_kifu.tsv",
          "tools/gfx_labelpaint.py (pass 94)", ""),
    Stage("patches/gfx_crossretouch.tsv",
          "tools/gfx_crossretouch.py (pass 110)", ""),
    Stage("patches/gfx_options_underline_hook.tsv",
          "tools/gfx_underline_hook.py", ""),
    Stage("patches/gfx_dlgnames.tsv",
          "passes 116/124/147 speaker-name accent", ""),
    Stage("patches/gfx_options_pass142.tsv",
          "tools/gfx_options_p142.py (pass 142)", ""),
    Stage("patches/nameentry_reorder_hook.tsv",
          "pass-160 CR-2 cave trampoline (CaveProof)", ""),
    Stage("patches/nameentry_cap7_hook.tsv",
          "pass-169 cap-7 integration (union of the 168s byte sources; decision 47)",
          "ruling 45: integration rows apply last, after every art stage"),
    Stage("patches/beg_oam_hook.tsv",
          "pass-174 beginner-page OAM pin + pass-180 freeplay skip",
          "fold chain: applies after nameentry_cap7_hook (row 1 folds over "
          "cap7's new word at 0x08005E18)"),
    Stage("patches/ring_oam_hook.tsv",
          "pass-179 gate trampoline",
          "fold chain: applies after beg_oam_hook (row 1's old 6cf02cfc = "
          "beg's new word)"),
    Stage("patches/nameentry_ascii_hook.tsv",
          "tools/build_nameentry_ascii.py (pass-190)", ""),
    Stage("patches/gfx_p205_crush_hook.tsv",
          "pass-205 door-box crush: force-raw record-writer gate (one halfword, "
          "0x08072638)",
          "fold chain: applies after nameentry_cap7_hook (its cave row 468520 "
          "reserves the writer run 468536 the hook byte lives in)"),
    Stage("patches/caret_u5_hook.tsv",
          "tools/build_caret_hook.py (pass 206): name-entry write-caret 8 px pitch "
          "(site 0x08005814 -> cave 0x0809FF48)", ""),
    Stage("patches/gfx_marker_icons.tsv",
          "tools/gfx_marker_icons.py (pass 211): kifu 黒/白 OBJ marker runs "
          "0x0BEE84/0x0E7F04 repainted as go-stone icons (decision 42 option b)", ""),
    Stage("patches/gfx_replay_label.tsv",
          "tools/gfx_replay_label.py (pass 218): GAMES replay-button word run "
          "0x4deb4c+0x180 repainted REPLAY over the gfx_kifu partial blanking", ""),
    Stage("patches/record_hdr.tsv",
          "pass 233: record-header row-0 width byte 0x07->0x0d (cap 15->27); "
          "named-save header renders fully (vision-proven); keyboard-flow "
          "clip fixed by the following record_hdr_name_hook stage", ""),
    Stage("patches/record_hdr_name_hook.tsv",
          "tools/build_record_hdr_hook.py (pass 233 continuation): marker-ext "
          "cave 0x08072602 bne -> cave 0x08072900 prepending \"Name \" to the "
          "bare name before the producer measures row 0, r2 = 0 for the "
          "horizontal plot; fixes the keyboard-flow \"Na\" clip (vision-proven "
          "crt_record + record_details; named-save flow untouched)", ""),
    Stage("patches/dlg_width_cave_hook.tsv",
          "pass 239: confirm-dialog max-width caller 0x08022946 -> cave "
          "0x0809FF20 counting glyphs x2 (the shared measure 0x080281F0 "
          "stays halfwidth, the render loop needs it for its break); "
          "\"Yes\" gets 3 glyph slots instead of 2 (vision-proven "
          "repro_erase)", ""),
    Stage("patches/name_colour_cave_hook.tsv",
          "pass 243/244: player name (87 40) draws in mode 0. Three "
          "renderers: the expander 0x08026E32 (cave 0x0809FF6C zeroes "
          "[sp+0x34]), the pair renderer 0x08027764 (cave 0x0809FF80 "
          "zeroes [r5+0x20] for pair 0x8740), and the story-dialog draw "
          "loop 0x08027Fxx (cave 0x0809FFB0 zeroes the mode slot "
          "[sp+0x614] for the 87 40 token, re-doing 0x56)", ""),
)

_PATH_RE = re.compile(r"patches/[A-Za-z0-9_.-]+\.tsv\Z")


def validate(rows=None):
    """Schema-check the registry; raise AssertionError naming the bad row.

    Catches the edits that would otherwise ship silently: a path outside
    patches/, a row with no provenance, the same stage twice (it would apply
    twice, the second pass drifting against its own output)."""
    rows = STAGES if rows is None else rows
    assert len(rows) > 0, "the stage registry is empty"
    seen = set()
    for i, s in enumerate(rows):
        assert isinstance(s, Stage) and len(s) == 3, \
            "stage row %d is not a Stage(path, owner, constraint): %r" % (i, s)
        path, owner, constraint = s
        assert isinstance(path, str) and _PATH_RE.match(path), \
            "stage row %d (%r): path must be patches/<name>.tsv" % (i, path)
        assert isinstance(owner, str) and owner.strip(), \
            "stage row %d (%s): owner/provenance is empty" % (i, path)
        assert isinstance(constraint, str), \
            'stage row %d (%s): constraint must be a string ("" = none)' % (i, path)
        assert path not in seen, "stage row %d: %s applies twice" % (i, path)
        seen.add(path)


def stage_paths():
    """The stage list in apply order: repo-relative paths, schema-validated.

    The one reader interface - build.py applies exactly this, and every gate
    that asks "what applies, in what order" reads it from here."""
    validate()
    return tuple(s.path for s in STAGES)