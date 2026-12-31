"""Retention-loop checker for `*-loop-map.json` (the rules of production-standard.md and brand-guidelines.md).

A loop map is {"format": "long"|"calm", "duration": s, "bridge": [...], "beats": [{start, end, stage, line, opens,
closes}]}. "long" is a story video, "calm" a mantra video. Errors break the loop; warnings are worth a look.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

STAGES = ("hook", "curiosity", "rehook", "payoff", "final")
MAIN_QUESTION_BY_S = 10        # ask the main question within about the first 10 seconds
STORY_BEAT_MAX_S = 40          # stories: a new question or detail every 20-40 seconds
MANTRA_BEAT_MAX_S = 90         # mantra videos: something new every 45-90 seconds
DEVANAGARI = re.compile("[ऀ-ॿ]")


@dataclass
class LoopReport:
    file: str
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors

    def as_dict(self) -> dict:
        return {"file": self.file, "ok": self.ok, "errors": self.errors, "warnings": self.warnings}


def _norm(text: str) -> str:
    return re.sub(r"[\s।,.?!'\"“”‘’:;—–-]+", "", text)


def _timeline(beats: list[dict], duration: float, report: LoopReport) -> None:
    if not beats:
        report.errors.append("no beats")
        return
    if beats[0]["start"] != 0:
        report.errors.append(f"first beat starts at {beats[0]['start']}s, not 0")
    for a, b in zip(beats, beats[1:]):
        if b["start"] != a["end"]:
            report.errors.append(f"gap or overlap between {a['end']}s and {b['start']}s")
    for b in beats:
        if b["end"] <= b["start"]:
            report.errors.append(f"beat at {b['start']}s ends before it starts")
    if beats[-1]["end"] != duration:
        report.errors.append(f"last beat ends at {beats[-1]['end']}s, duration is {duration}s")


def _stages(beats: list[dict], report: LoopReport) -> None:
    for b in beats:
        if b["stage"] not in STAGES:
            report.errors.append(f"{b['start']}s: unknown stage '{b['stage']}'")
    if beats and beats[0]["stage"] != "hook":
        report.errors.append("the first beat is not the hook")
    if sum(b["stage"] == "hook" for b in beats) > 1:
        report.errors.append("more than one hook")
    if beats and beats[-1]["stage"] != "final":
        report.errors.append("the last beat is not 'final'")


def _loops(beats: list[dict], bridge: list[str], report: LoopReport) -> None:
    open_now: dict[str, float] = {}
    for b in beats:
        for name in b["closes"]:
            if name not in open_now:
                report.errors.append(f"{b['start']}s: closes '{name}', which is not open")
            open_now.pop(name, None)
        for name in b["opens"]:
            if name in open_now:
                report.warnings.append(f"{b['start']}s: opens '{name}' again while it is still open")
            open_now[name] = b["start"]
    for name, since in open_now.items():
        if name not in bridge:
            report.errors.append(f"question '{name}' opened at {since}s is never answered")
    for name in bridge:
        if name not in open_now:
            report.warnings.append(f"bridge '{name}' is not left open at the end")
    first_open = next((b["start"] for b in beats if b["opens"]), None)
    if first_open is None:
        report.errors.append("no question is ever opened")
    elif first_open > MAIN_QUESTION_BY_S:
        report.errors.append(f"main question opens at {first_open}s, after the first {MAIN_QUESTION_BY_S}s")
    final = beats[-1] if beats else None
    if final and [n for n in final["opens"] if n not in bridge]:
        report.errors.append("the final beat opens a new question (only a bridge may stay open)")


def _pace(beats: list[dict], fmt: str, report: LoopReport) -> None:
    limit = STORY_BEAT_MAX_S if fmt == "long" else MANTRA_BEAT_MAX_S
    for b in beats[:-1]:                                  # the calm ending may be long
        if b["end"] - b["start"] > limit:
            report.warnings.append(f"{b['start']}-{b['end']}s: {b['end'] - b['start']}s with nothing new "
                                   f"(aim at most {limit}s)")
    rehooks = [_norm(b["line"]) for b in beats if b["stage"] == "rehook"]
    if len(rehooks) != len(set(rehooks)):
        report.warnings.append("the same re-hook line is used twice")


def _heard(beats: list[dict], script: str, report: LoopReport) -> None:
    """Every Devanagari question in the map must be heard in the script."""
    said = _norm(script)
    for b in beats:
        line = b["line"]
        if DEVANAGARI.search(line) and "?" in line and _norm(line) not in said:
            report.errors.append(f"{b['start']}s: question not found in the script: {line}")


def check_map(data: dict, name: str = "", script: str = "") -> LoopReport:
    report = LoopReport(name)
    beats = sorted(data.get("beats", []), key=lambda b: b["start"])
    fmt = data.get("format", "long")
    if fmt not in ("long", "calm"):
        report.errors.append(f"unknown format '{fmt}'")
    _timeline(beats, data.get("duration", 0), report)
    _stages(beats, report)
    _loops(beats, data.get("bridge", []), report)
    _pace(beats, fmt, report)
    if script:
        _heard(beats, script, report)
    return report


def script_for(map_file: Path) -> str:
    """The script a story map belongs to: story-script.md beside it, or episode.md for an episode map."""
    folder = map_file.parent
    names = {"story-loop-map.json": "story-script.md", "episode-loop-map.json": "episode.md",
             "loop-map.json": "script.md"}
    target = folder / names.get(map_file.name, "")
    return target.read_text(encoding="utf-8") if target.is_file() and target.name else ""


def check_topic(topic_dir: Path) -> list[LoopReport]:
    reports = []
    for map_file in sorted(Path(topic_dir).rglob("*loop-map.json")):
        if "production" in map_file.parts:
            continue
        data = json.loads(map_file.read_text(encoding="utf-8"))
        script = script_for(map_file) if data.get("format") == "long" else ""
        reports.append(check_map(data, map_file.relative_to(topic_dir).as_posix(), script))
    return reports
