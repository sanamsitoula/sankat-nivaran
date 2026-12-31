"""Gold-standard bhajan scene prompts (`song-scene-prompts.md`) -> production `scene.txt` + `scene_b.txt`.

Round 1 (the person) goes to scene.txt; rounds 2 and 3 (the story, the prayer) go to scene_b.txt as repeat-pass
scenes. Image prompts are copied word for word. Only the camera move changes: no zoom, pan, push-in or glide
(Sanam, 2026-12-31). Each scene gets 4 camera beats, as the gold standard asks for 3 or 4 clips per scene.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from pipeline.lyrics import TAG

SCENE_HEAD = re.compile(r"(?m)^### Scene (?P<n>\d+) · (?P<time>[^·\n]+?)(?: · (?P<title>[^\n]+))?\s*$")
ROUND_HEAD = re.compile(r"(?m)^## Round (?P<r>\d+)")
TEXT_BLOCK = re.compile(r"```text\n(?P<body>.+?)\n```", re.S)
TIME = re.compile(r"(?P<m>\d+):(?P<s>\d\d)")
CAMERA_SENTENCE = re.compile(r"\b(push-in|glide|pan|panning|zoom|pull|dolly|orbit|tilt|camera|handheld|static|tripod)\b",
                             re.I)
STILL = "camera still; the movement comes from the scene itself"
ROUND_SECONDS = 300
MINIATURE = "Hand-painted Indian miniature"
TITLE_SECTIONS = (("final chorus", "Chorus 3"), ("chant", "Outro"), ("opening line", "Intro"), ("verse 1", "Verse 1"),
                  ("verse 2", "Verse 2"), ("verse 3", "Verse 3"), ("verse 4", "Verse 4"), ("break line", "Bridge"))


class SceneError(ValueError):
    """The scene prompts cannot be read."""


@dataclass(frozen=True)
class GoldScene:
    number: int
    round: int
    start: int
    time: str
    title: str
    image: str
    motion: str
    camera: str
    detail: str


def seconds(text: str) -> int:
    found = TIME.search(text)
    return int(found.group("m")) * 60 + int(found.group("s")) if found else 0


def _motion(video: str) -> tuple[str, str]:
    """(motion sentence(s), camera beat) from 'Animate this image, 8 seconds. <motion>. <camera>. Calm, ...'."""
    body = re.sub(r"^Animate this image, \d+ seconds\.\s*", "", video.strip())
    body = body.split("Calm, natural speed", 1)[0]
    sentences = [s.strip() for s in re.split(r"(?<=\.)\s+", body) if s.strip()]
    camera = [s for s in sentences if CAMERA_SENTENCE.search(s)]
    motion = " ".join(s for s in sentences if s not in camera).rstrip(".")
    still = any("still" in s.lower() for s in camera)
    return motion, ("camera almost still" if still else STILL)


def parse(markdown: str) -> list[GoldScene]:
    rounds = [(m.start(), int(m.group("r"))) for m in ROUND_HEAD.finditer(markdown)]
    heads = list(SCENE_HEAD.finditer(markdown))
    if not heads:
        raise SceneError("no '### Scene N · time' headings")
    out = []
    for i, head in enumerate(heads):
        block = markdown[head.end(): heads[i + 1].start() if i + 1 < len(heads) else len(markdown)]
        block = re.split(r"(?m)^## ", block, maxsplit=1)[0]
        texts = TEXT_BLOCK.findall(block)
        if len(texts) < 2:
            raise SceneError(f"scene {head.group('n')}: needs an image prompt and a video prompt")
        detail = re.search(r"\*\*Close detail clip:\*\*\s*(.+)", block)
        motion, camera = _motion(texts[1])
        round_no = max([r for pos, r in rounds if pos < head.start()] or [1])
        out.append(GoldScene(int(head.group("n")), round_no, seconds(head.group("time")), head.group("time").strip(),
                             (head.group("title") or "").strip(), texts[0].strip(), motion, camera,
                             detail.group(1).strip().rstrip(".") if detail else ""))
    return out


def lyric_sections(lyrics_txt: str) -> list[tuple[str, float]]:
    """(pipeline section name, weight) in sung order, named the way the music-video pipeline names them."""
    found: list[tuple[str, int]] = []
    for raw in lyrics_txt.split("FULL LYRICS", 1)[-1].splitlines():
        tag = TAG.match(raw)
        if tag:
            found.append((tag.group("body").strip(), 0))
        elif found and raw.strip():
            found[-1] = (found[-1][0], found[-1][1] + 1)
    out, chorus = [], 0
    for name, lines in found:
        low = name.lower()
        if "chorus" in low:
            chorus += 1
            out.append((f"Chorus {chorus}", float(max(lines, 1))))
        elif low == "instrumental":
            out.append(("Interlude", 6.0))
        elif low == "intro":
            out.append(("Intro", 2.0 * max(lines, 1)))
        elif low == "outro":
            out.append(("Outro", 1.5 * max(lines, 1) + 1))
        else:
            out.append((name, float(max(lines, 1))))
    return out


def section_at(sections: list[tuple[str, float]], offset: int, total: int = ROUND_SECONDS) -> str:
    weight = sum(w for _, w in sections) or 1.0
    edge = 0.0
    for name, w in sections:
        edge += w / weight * total
        if offset < edge:
            return name
    return sections[-1][0] if sections else "Verse 1"


def section_for(scene: GoldScene, sections: list[tuple[str, float]]) -> str:
    low = scene.title.lower()
    if low:
        for words, name in TITLE_SECTIONS:
            if words in low:
                if name == "Chorus 3":
                    return next((n for n, _ in reversed(sections) if n.startswith("Chorus")), name)
                return name
        if "chorus" in low:
            choruses = [n for n, _ in sections if n.startswith("Chorus")]
            return choruses[0] if choruses else "Chorus 1"
    return section_at(sections, scene.start - (scene.round - 1) * ROUND_SECONDS)


def block(scene: GoldScene, section: str) -> str:
    repeat = scene.round > 1
    style = "Indian miniature (deity and story)" if scene.image.startswith(MINIATURE) else "documentary still (person)"
    detail = scene.detail or "the main object of this scene, very close"
    beats = " -> ".join([f"Wide view, {scene.camera}", "Medium view of the same moment, from a new angle",
                         f"Close detail: {detail}", "Another angle as the line ends, camera still"])
    title = scene.title or f"Round {scene.round}"
    motion = f" Motion: {scene.motion}." if scene.motion else ""
    return "\n".join([
        f"## SCENE {scene.number} — {title} ({scene.time})",
        f"**Section:** {section}{' (repeat)' if repeat else ''}",
        f"**Style:** {style}",
        "**IMAGE + VIDEO PROMPT:**",
        f"{scene.image}{motion} Calm, natural speed. Keep the same face, clothes and place. No talking, no flashing, no text.",
        f"**CAMERA:** {beats}",
        f"**ANIMATION:** {scene.motion or 'small natural movement inside the picture'}",
        "", "---", ""])


def header(part: str, topic: dict, characters: str) -> str:
    return f"""# 🪷 SCENE SHEET {part} | {topic['title']} | Sankat Nivaran {topic['no']}
Song: {topic['dir']} | Sankat Nivaran · संकट निवारण | 16:9 1080p

Made by `python -m pipeline scaffold` from the gold standard {topic['gold_scenes']} (read-only). Image prompts are word
for word. Changed only: camera moves (no push-in, glide, zoom or pan) and 4 camera beats per scene. Quiet, dignified
sadness is allowed; no crying; the video ends in peace.

> **MASTER STYLE:** Two styles, named at the start of every prompt: hand-painted Indian miniature illustration for deities and the story; photorealistic Indian documentary film still for the person's life. Calm, natural motion, 16:9, the same faces in every shot.
>
> **CHARACTER LOCK:** {characters}
>
> **NEGATIVE:** text, logo, watermark, plastic skin, extra fingers, glowing particles, neon, wounds, crying, tears, loud crying, zoom, pan, push-in, pull-back, gore

"""


def character_lock(markdown: str) -> str:
    """Short character list from the reference prompts (bold names) for the CHARACTER LOCK line."""
    names = re.findall(r"(?m)^\*\*(?P<name>[^*\n]+)\*\*\s*$", markdown.split("## Round", 1)[0])
    names = [n for n in names if n.lower() not in ("image prompt", "video prompt")]
    return "; ".join(names) + " (faces as in reference/character_prompts.md)" if names else \
        "the faces in reference/character_prompts.md"


def sheets(markdown: str, lyrics_txt: str, topic: dict) -> dict[str, str]:
    scenes = parse(markdown)
    sections = lyric_sections(lyrics_txt)
    lock = character_lock(markdown)
    first = [block(s, section_for(s, sections)) for s in scenes if s.round == 1]
    later = [block(s, section_for(s, sections)) for s in scenes if s.round > 1]
    return {"scene.txt": header("(round 1: the person)", topic, lock) + "\n".join(first),
            "scene_b.txt": header("(rounds 2 and 3: the story, the prayer)", topic, lock) + "\n".join(later)}


def reference_section(markdown: str) -> str:
    found = re.search(r"(?ms)^## Reference picture prompts\s*\n(?P<body>.+?)(?=^## )", markdown)
    return found.group("body").strip() if found else ""
