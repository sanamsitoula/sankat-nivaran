"""python -m pytest pipeline -q   (from sankat-nivaran/sankat-nivaran)"""
from __future__ import annotations

import dataclasses
import json
from pathlib import Path

import pytest

from pipeline import loop_check, lyrics, sanskrit, scaffold, scenes
from pipeline.topics import all_topics, pick_batch

REPO = Path(__file__).resolve().parent.parent

GOLD = """[Intro: solo voice, tanpura only]
जब कोई न सुने, तब कौन सुनेगा?
[Spoken: soft]
हरि सुनते हैं।

[Chorus]
ॐ नमो नारायणाय

[Break, spoken: music almost stops]
अब बस तुम हो।

[Final Chorus: small chorus]
ॐ नमो नारायणाय

[Chant: steady]
ॐ नमो नारायणाय
[Outro: fade]
ॐ नमो नारायणाय
"""


def beat(start, end, stage, opens=(), closes=(), line="x"):
    return {"start": start, "end": end, "stage": stage, "line": line, "opens": list(opens), "closes": list(closes)}


def good_map():
    return {"format": "long", "duration": 90, "bridge": ["next"], "beats": [
        beat(0, 20, "hook", opens=["who"]), beat(20, 50, "curiosity"), beat(50, 70, "payoff", closes=["who"]),
        beat(70, 90, "final", opens=["next"])]}


def test_convert_keeps_every_sung_line_and_only_standard_tags():
    text, arrangement = lyrics.convert(GOLD)
    assert lyrics.sung_lines(text) == lyrics.sung_lines(GOLD)
    tags = [line for line in text.splitlines() if line.startswith("[")]
    assert tags == ["[Intro]", "[Chorus 1]", "[Bridge]", "[Final Chorus]", "[Outro]"]
    joined = "\n".join(arrangement)
    assert "line 2 SPOKEN, not sung: soft" in joined
    assert "Bridge: line 1 SPOKEN, not sung" in joined


def test_unknown_tag_is_refused():
    with pytest.raises(lyrics.LyricsError):
        lyrics.convert("[Rap: fast]\nहरि")


def test_good_loop_map_passes():
    assert loop_check.check_map(good_map()).ok


def test_unanswered_question_late_question_and_gap_fail():
    data = good_map()
    data["beats"][2]["closes"] = []
    data["beats"][0]["opens"] = []
    data["beats"][1]["opens"] = ["who"]
    data["beats"][3]["start"] = 75
    errors = " ".join(loop_check.check_map(data).errors)
    assert "never answered" in errors and "after the first" in errors and "gap or overlap" in errors


def test_closing_a_question_that_was_never_opened_fails():
    data = good_map()
    data["beats"][1]["closes"] = ["ghost"]
    assert any("not open" in e for e in loop_check.check_map(data).errors)


def test_every_gold_standard_loop_map_passes():
    bad = [f"{t.dir}/{r.file}: {r.errors}" for t in all_topics(REPO).values()
           for r in loop_check.check_topic(t.folder) if not r.ok]
    assert bad == [], "\n".join(bad[:10])


def test_sanskrit_text_errors_are_found():
    text = "FULL LYRICS\n[Chorus 1]\nॐ नमो नारायणाय x2\nom namo\nनमो  ाराय\n"
    errors = " ".join(sanskrit.check(text, REPO).errors)
    assert "repeat" in errors and "Latin" in errors and "starts with a vowel sign" in errors


def test_a_misspelled_verified_line_is_an_error():
    text = "FULL LYRICS\n[Verse 1]\nयदा यदा हि धर्मस्य ग्लानिर्भवती भारत\n"
    assert any("spelled differently" in e for e in sanskrit.check(text, REPO).errors)


def test_compare_take_lists_missing_and_changed_words():
    text = "FULL LYRICS\n[Chorus 1]\nॐ नमो नारायणाय\nहरि सुनते हैं\n"
    result = sanskrit.compare_take(text, "ॐ नमो नारायन हरि हैं")
    kinds = {c["kind"] for c in result["changes"]}
    assert not result["ok"] and kinds == {"replace", "delete"}


def test_scene_sheets_have_no_camera_moves_and_parse_in_rounds():
    topic = all_topics(REPO)["008-dhruva-stepmother"]
    md = topic.gold("song-scene-prompts.md").read_text(encoding="utf-8")
    meta = topic.as_dict("t")
    song = lyrics.read_prompt(topic.gold("song-single.md").read_text(encoding="utf-8"))
    out = scenes.sheets(md, lyrics.brief(song, meta), meta)
    for text in out.values():
        camera = [line for line in text.splitlines() if line.startswith("**CAMERA:**")]
        assert camera and not any(w in " ".join(camera).lower() for w in ("push-in", "glide", "zoom", " pan"))
    assert "(repeat)" in out["scene_b.txt"] and "(repeat)" not in out["scene.txt"]


def test_scaffold_never_overwrites_and_refuses_a_locked_folder(tmp_path):
    topic = all_topics(REPO)["008-dhruva-stepmother"]

    class Here(type(topic)):
        @property
        def production(self):
            return tmp_path / "production"

    here = Here(**{f.name: getattr(topic, f.name) for f in dataclasses.fields(topic)})
    assert "lyrics.txt" in scaffold.build(here)
    (here.production / "lyrics.txt").write_text("hand edit", encoding="utf-8")
    assert scaffold.build(here) == []
    assert (here.production / "lyrics.txt").read_text(encoding="utf-8") == "hand edit"
    (here.production / "out" / "done.mp4").write_bytes(b"x")
    with pytest.raises(PermissionError):
        scaffold.build(here, force=True)
    state = json.loads((here.production / "musicvideo.json").read_text(encoding="utf-8"))
    assert state["channel"] == "sankat-nivaran"


def test_batch_starts_with_the_upcoming_list_and_has_no_repeats():
    chosen = pick_batch(REPO, 50)
    assert len(chosen) == len(set(chosen)) == 50
    assert chosen[0] == "008-dhruva-stepmother"
