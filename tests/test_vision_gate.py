#!/usr/bin/env python3
"""The vision gate's own tests: the deterministic predicates must catch the bugs a
judge would have caught (a literal token shipped in en, kana left in en), the verdict
merge must not pass a half-answered judgment, and a stale render pin or a PENDING
row must fail `check` - a verdict taken on old tables must not keep passing.
"""
import hashlib
import json

import pytest

import _boot # noqa: F401
import vision_gate  # noqa: E402


def test_audit_texts_catches_literal_token(tmp_path):
    (tmp_path / "script.tsv").write_text(
        "0x100\t4\tテスト\tThis is @NAME@.\t0x200000\n", encoding="utf-8")
    bad = vision_gate.audit_texts(["script.tsv"], root=str(tmp_path))
    assert any("@NAME@" in b for b in bad), bad


def test_audit_texts_catches_kana_in_en(tmp_path):
    (tmp_path / "script.tsv").write_text(
        "0x100\t4\tテスト\tTora, とら\t0x200000\n", encoding="utf-8")
    bad = vision_gate.audit_texts(["script.tsv"], root=str(tmp_path))
    assert any("kana" in b for b in bad), bad


def test_audit_texts_clean(tmp_path):
    (tmp_path / "script.tsv").write_text(
        "# comment\n0x100\t4\tテスト\tClean line.\t0x200000\n"
        "0x104\t4\t黒%d目\tBlack %d\t0x200004\n", encoding="utf-8")
    assert vision_gate.audit_texts(["script.tsv"], root=str(tmp_path)) == []


def test_audit_texts_flags_invented_format_token(tmp_path):
    (tmp_path / "script.tsv").write_text(
        "0x100\t4\tテスト\tLost %s lines\t0x200000\n", encoding="utf-8")
    bad = vision_gate.audit_texts(["script.tsv"], root=str(tmp_path))
    assert any("%s" in b for b in bad), bad


def test_rendered_len_ignores_color_and_counts_tokens():
    # color markup is zero-width engine control; speaker markup renders as its name;
    # the name token renders as up to an 8-char name.
    assert vision_gate.rendered_len("@RED@dead@ENDCOLOR@") == len("dead")
    assert vision_gate.rendered_len("ⅢHikaruⅠ said hi") == len("Hikaru said hi")
    assert vision_gate.rendered_len("Ⅲ①Ⅰ wins") == 8 + len(" wins")


def test_verdict_from_answers_matrix():
    good = {"kana": "no", "token": "no", "garble": "no", "style": "yes"}
    assert vision_gate.verdict_from_answers(good) == "pass"
    assert vision_gate.verdict_from_answers(dict(good, kana="yes")) == "fail"
    assert vision_gate.verdict_from_answers(dict(good, style="no")) == "fail"
    assert vision_gate.verdict_from_answers({"kana": "no"}) == "fail"


def test_manifest_roundtrip_and_stale_pin(monkeypatch, tmp_path):
    monkeypatch.setattr(vision_gate, "MANIFEST", str(tmp_path / "m.tsv"))
    monkeypatch.setattr(vision_gate, "render_inputs_sha", lambda: "pin1")
    # the real tour needs the mGBA host (and re-execs under ensure_env, which
    # would take the pytest session with it): fake the screen list here.
    monkeypatch.setattr(vision_gate, "tour_screens",
                        lambda: [("a", "r.txt", ["s.png"])])
    shot = tmp_path / "s.png"
    shot.write_bytes(b"png-a")
    vision_gate.write_manifest(
        "pin1", [["a", "r", str(shot),
                  hashlib.sha1(shot.read_bytes()).hexdigest(), "PENDING", "", ""]])
    render, rows = vision_gate.read_manifest()
    assert render == "pin1" and rows[0][0] == "a" and rows[0][4] == "PENDING"
    # merge a verdict, then stale the pin: check must refuse, not trust the old verdict
    vjson = tmp_path / "v.json"
    vjson.write_text(json.dumps({"a": {"answers": vision_gate.REQUIRED_ANSWERS,
                                       "model": "m"}}), encoding="utf-8")
    assert vision_gate.main(["verdicts", str(vjson)]) == 0
    _, rows = vision_gate.read_manifest()
    assert rows[0][4] == "pass"
    assert vision_gate.cmd_check(vision_gate.argparse.Namespace(rom=None)) == 0
    monkeypatch.setattr(vision_gate, "render_inputs_sha", lambda: "pin2")
    assert vision_gate.cmd_check(vision_gate.argparse.Namespace(rom=None)) == 1


def test_check_passes_when_judged_and_fresh(monkeypatch, tmp_path):
    # fake screen list: the real tour needs the mGBA host and re-execs the
    # process under ensure_env, which would kill the pytest session.
    names = ["scr"]
    monkeypatch.setattr(vision_gate, "tour_screens",
                        lambda: [(n, "r.txt", [n + "_en.png"]) for n in names])
    monkeypatch.setattr(vision_gate, "render_inputs_sha", lambda: "pin1")
    shots = tmp_path / "shots"
    shots.mkdir()
    for n in names:
        (shots / (n + "_en.png")).write_bytes(b"png-" + n.encode())
    monkeypatch.setattr(vision_gate, "SHOTS", str(shots))
    monkeypatch.setattr(vision_gate, "MANIFEST", str(tmp_path / "m.tsv"))
    vision_gate.main(["record"])
    vjson = tmp_path / "v.json"
    vjson.write_text(json.dumps({n: {"answers": vision_gate.REQUIRED_ANSWERS,
                                     "model": "m"} for n in names}), encoding="utf-8")
    assert vision_gate.main(["verdicts", str(vjson)]) == 0
    assert vision_gate.cmd_check(vision_gate.argparse.Namespace(rom=None)) == 0
    # a shot that changes under the manifest fails the gate
    (shots / (names[0] + "_en.png")).write_bytes(b"changed")
    assert vision_gate.cmd_check(vision_gate.argparse.Namespace(rom=None)) == 1


def test_shipped_tables_have_no_tokens_or_kana():
    assert vision_gate.audit_texts(vision_gate.TEXT_TSVS) == []


# --- known_open: the one escape hatch, for garble that is a ledgered open bug ---

def _one_screen_manifest(monkeypatch, tmp_path, rows):
    monkeypatch.setattr(vision_gate, "MANIFEST", str(tmp_path / "m.tsv"))
    monkeypatch.setattr(vision_gate, "render_inputs_sha", lambda: "pin1")
    monkeypatch.setattr(vision_gate, "tour_screens",
                        lambda: [(r[0], "r.txt", ["s.png"]) for r in rows])
    monkeypatch.setattr(vision_gate, "SHOTS", str(tmp_path))
    shots = {}
    for i, r in enumerate(rows):
        p = tmp_path / ("shot%d.png" % i)
        p.write_bytes(b"png-%d" % i)
        shots[i] = (str(p), hashlib.sha1(p.read_bytes()).hexdigest())
    full = [[r[0], r[1], shots[i][0], shots[i][1]] + r[4:] for i, r in enumerate(rows)]
    vision_gate.write_manifest("pin1", full)
    return full


def _merge(monkeypatch, tmp_path, answers, known_open):
    vjson = tmp_path / "v.json"
    v = {"answers": answers, "model": "m"}
    if known_open is not None:
        v["known_open"] = known_open
    vjson.write_text(json.dumps({"scr": v}), encoding="utf-8")
    return vision_gate.main(["verdicts", str(vjson)])


def test_merge_refuses_known_open_ref_not_in_ledger(monkeypatch, tmp_path):
    _one_screen_manifest(monkeypatch, tmp_path,
                         [["scr", "r.txt", "s.png", "h", "PENDING", "", "", ""]])
    garbled = dict(vision_gate.REQUIRED_ANSWERS, garble="yes")
    with pytest.raises(SystemExit):
        _merge(monkeypatch, tmp_path, garbled, {"bug": "no-such-entry", "note": "why"})


def test_merge_refuses_known_open_without_note(monkeypatch, tmp_path):
    _one_screen_manifest(monkeypatch, tmp_path,
                         [["scr", "r.txt", "s.png", "h", "PENDING", "", "", ""]])
    garbled = dict(vision_gate.REQUIRED_ANSWERS, garble="yes")
    with pytest.raises(SystemExit):
        _merge(monkeypatch, tmp_path, garbled, {"bug": "Class A", "note": "  "})


def test_merge_accepts_ledgered_exception_and_carries_ref(monkeypatch, tmp_path):
    _one_screen_manifest(monkeypatch, tmp_path,
                         [["scr", "r.txt", "s.png", "h", "PENDING", "", "", ""]])
    garbled = dict(vision_gate.REQUIRED_ANSWERS, garble="yes")
    assert _merge(monkeypatch, tmp_path, garbled,
                  {"bug": "Class A", "note": "engine slot layout, open"}) == 0
    _, rows = vision_gate.read_manifest()
    assert rows[0][4] == "fail" and rows[0][7] == "Class A"


def _check_args():
    return vision_gate.argparse.Namespace(rom=None)


def test_check_excepts_ledgered_garble_but_not_the_rest(monkeypatch, tmp_path):
    rows = [["scr", "r.txt", "s.png", "h", "PENDING", "", "", ""]]
    _one_screen_manifest(monkeypatch, tmp_path, rows)
    garbled = dict(vision_gate.REQUIRED_ANSWERS, garble="yes")
    assert _merge(monkeypatch, tmp_path, garbled,
                  {"bug": "Class A", "note": "engine slot layout, open"}) == 0
    monkeypatch.setattr(vision_gate, "render_inputs_sha", lambda: "pin1")
    assert vision_gate.cmd_check(_check_args()) == 0
    # same garble without the exception fails the gate
    _one_screen_manifest(monkeypatch, tmp_path, rows)
    assert _merge(monkeypatch, tmp_path, garbled, None) == 0
    assert vision_gate.cmd_check(_check_args()) == 1


def test_check_refuses_stale_exception_on_a_passing_screen(monkeypatch, tmp_path):
    rows = [["scr", "r.txt", "s.png", "h", "PENDING", "", "", ""]]
    _one_screen_manifest(monkeypatch, tmp_path, rows)
    assert _merge(monkeypatch, tmp_path, vision_gate.REQUIRED_ANSWERS,
                  {"bug": "Class A", "note": "stale"}) == 0
    monkeypatch.setattr(vision_gate, "render_inputs_sha", lambda: "pin1")
    assert vision_gate.cmd_check(_check_args()) == 1
