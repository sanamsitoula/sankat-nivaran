"""Build `<topic>/production/`, the music-video song folder, from the gold-standard files of one topic.

Gold-standard files are only read. A file already in production/ is kept (pass force to rebuild it), and a
production folder with a finished video in out/ is locked: nothing is written into it.
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

from pipeline import lyrics, scenes
from pipeline.topics import Topic

NEPAL = timezone(timedelta(hours=5, minutes=45))
EMPTY_DIRS = ("music", "storyboard", "plan", "clips", "work", "out", "review", "reference")
LOOK = ("RENDER STYLE: two fixed styles, each named at the start of its own prompt: hand-painted Indian miniature "
        "illustration with soft watercolour paper texture, restrained gold, deep indigo and earth colours for deities "
        "and the story; photorealistic Indian documentary film still with natural skin, window light and muted earth "
        "tones for the person's life. Calm natural motion inside the picture, camera still, 16:9, the same faces in "
        "every shot. No text, no zoom, no pan.\n")


def now() -> str:
    return datetime.now(NEPAL).strftime("%Y-%m-%dT%H:%M:%S+05:45")


def locked(topic: Topic) -> bool:
    out = topic.production / "out"
    return out.is_dir() and any(out.glob("*.mp4"))


def _arr_spec(song: lyrics.SongPrompt, topic: Topic, lyric_txt: str) -> str:
    music = re.search(r"(?m)^MUSIC:\s*(.+)$", song.prompt)
    voice = re.search(r"(?m)^VOICE:\s*(.+?)\.", song.prompt)
    instruments = re.search(r"\.\s*([^.]*(?:tanpura|bansuri|tabla|santoor|veena|dholak|harmonium)[^.]*)\.",
                            music.group(1) if music else "", re.I)
    _, arrangement = lyrics.convert(song.lyrics)
    notes = {line[2:].split(":", 1)[0]: line.split(":", 1)[1].strip() for line in arrangement}
    rows = []
    for name, _ in scenes.lyric_sections(lyric_txt):
        label = {"Interlude": "Instrumental"}.get(name, name)
        texture = notes.get(label, "")
        rows.append(f'  - section: "{label}"\n    bars: null' + (f'\n    texture: "{texture}"' if texture else ""))
    return f"""# ARR-SPEC (mc-workflow format). Made by `python -m pipeline scaffold` from {topic.as_dict()['gold_song']}.
# Bars are set from the chosen take, never guessed.
title: "{song.title}"
topic: "{topic.no}"
problem: "{topic.problem}"
mantra: "{topic.mantra}"
channel: "Sankat Nivaran · संकट निवारण"
bpm: {song.tempo or 68}
meter: "4/4, slow and steady"
key: null
lead_voice: "{voice.group(1).strip() if voice else 'one mature Indian devotional singer'}"
instruments: "{instruments.group(1).strip() if instruments else ''}"
loudness_target: "-14 LUFS"
true_peak_limit: "-1.0 dBTP"
vocal_over_music_db: "+1 dB or more (audit), +3 to +6 dB aimed"
length: "{lyrics.minutes_label(song.minutes)} (played three times = about 15:00)"
structure:
{chr(10).join(rows)}
rules:
  - "no riser, bass drop or cliffhanger inside a mantra (brand-guidelines.md section 3)"
  - "one voice or one clean unison at a time"
"""


def _first_line(map_file: Path) -> str:
    if not map_file.is_file():
        return ""
    beats = json.loads(map_file.read_text(encoding="utf-8")).get("beats", [])
    return beats[0]["line"] if beats else ""


def _story_md(topic: Topic) -> str:
    readme = topic.folder / "README.md"
    person = ""
    if readme.is_file():
        paras = [p.strip() for p in readme.read_text(encoding="utf-8").split("\n\n")]
        person = next((p for p in paras[1:] if p and not p.startswith(("**", "#", "|"))), "")
    hook = _first_line(topic.gold("story-loop-map.json"))
    return f"""# {topic.story}: story summary for production

Short summary only. The checked text is the gold standard: `{topic.gold('story-script.md').relative_to(topic.folder).as_posix()}`
and `references.md`. Never change the story here; change it there and copy again.

- **Problem:** {topic.problem}
- **Mantra:** {topic.mantra}
- **Story:** {topic.story}
- **Person (made up, never a testimonial):** {person or 'see the gold-standard story script'}
- **Story hook:** {hook}

## To fill in later
- [ ] The story in 4 short steps, from the gold-standard script
- [ ] The lesson, marked "यह हमारी अपनी समझ है"
- [ ] The care line (prayer beside real help, never instead of it)
"""


def _choreography_md(topic: Topic, song: lyrics.SongPrompt) -> str:
    song_hook = _first_line(topic.gold("song-loop-map.json"))
    story_hook = _first_line(topic.gold("story-loop-map.json"))
    return f"""# {song.title}: hook, sing-along gestures, VSC and content plan

Gokul's choreography file, adapted to a calm adult channel. Items marked **TO DO** are filled in later and need
Sanam's yes.

- **Topic:** {topic.no} · **Problem:** {topic.problem} · **Mantra:** {topic.mantra} · **Story:** {topic.story}

## 1. V: the hook in the first seconds (from the gold-standard loop maps)
- **Mantra video:** {song_hook}
- **Story video:** {story_hook}
- Start inside the picture: no logo, no greeting, no title card.

## 2. Sing-along gestures for the family (TO DO)
Calm and seated, easy for elders. No dance, no jumping.
- Refrain: palms joined at the heart, a small bow.
- One gesture for the story verse: ____
- Chant: eyes closed, hands resting, steady breath.

## 3. S: the recurring world
Same look on every topic: miniature + documentary styles, indigo and copper, the lotus-and-flame logo, the calm
voice (`brand-guidelines.md`). Each topic has its own made-up person.

## 4. C: content ladder from one topic
1. Mantra bhajan (main, about 15 min): the song three times (the person, the story, the prayer).
2. Story video: `{topic.gold('story-script.md').relative_to(topic.folder).as_posix()}`.
3. Single song (about 5 min): one round.
4. Three Shorts, 9:16 (TO DO): a human moment, one story reveal, one prayer line with its meaning.
5. Carousel and story teaser (TO DO): 4:5 slides from the approved round-2 stills.

## 5. SEO packaging
Use the gold standard `{topic.gold('upload-details.md').relative_to(topic.folder).as_posix()}` as it is.
"""


def _write(path: Path, text: str, force: bool, made: list[str]) -> None:
    if path.exists() and not force:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    made.append(path.name)


def build(topic: Topic, force: bool = False) -> list[str]:
    """Write the production folder of one topic. Returns the files written."""
    if locked(topic):
        raise PermissionError(f"{topic.dir}: production/out has a finished video, the folder is locked")
    song_md = topic.gold("song-single.md").read_text(encoding="utf-8")
    scene_md = topic.gold("song-scene-prompts.md").read_text(encoding="utf-8")
    song = lyrics.read_prompt(song_md)
    meta = topic.as_dict(song.title)
    prod = topic.production
    made: list[str] = []
    lyric_txt = lyrics.brief(song, meta)
    _write(prod / "lyrics.txt", lyric_txt, force, made)
    lyric_txt = (prod / "lyrics.txt").read_text(encoding="utf-8")
    for name, text in scenes.sheets(scene_md, lyric_txt, meta).items():
        _write(prod / name, text, force, made)
    refs = scenes.reference_section(scene_md)
    _write(prod / "reference" / "character_prompts.md",
           f"# Character references for {topic.dir}\n\nCopied word for word from the gold standard "
           f"`{meta['gold_scenes']}`. Make each picture with a free image model, then **STOP: Sanam approves them "
           f"before any clip.** Save the main one as `reference/character.jpg`.\n\n{refs}\n", force, made)
    _write(prod / "look.txt", LOOK, force, made)
    _write(prod / "arr-spec.yaml", _arr_spec(song, topic, lyric_txt), force, made)
    _write(prod / "story.md", _story_md(topic), force, made)
    _write(prod / "choreography_and_vsc.md", _choreography_md(topic, song), force, made)
    state = {"song": topic.dir, "title": song.title, "channel": "sankat-nivaran", "topic": topic.no,
             "problem": topic.problem, "mantra": topic.mantra, "story": topic.story, "generator": None,
             "tempo": f"{song.tempo or 68} BPM", "key": None, "gold_standard": meta["gold_song"].rsplit("/", 2)[0],
             "status": "text ready; no music, picture or clip made yet"}
    _write(prod / "musicvideo.json", json.dumps(state, ensure_ascii=False, indent=2) + "\n", force, made)
    for name in EMPTY_DIRS:
        folder = prod / name
        folder.mkdir(parents=True, exist_ok=True)
        if not any(folder.iterdir()):
            (folder / ".gitkeep").write_text("", encoding="utf-8")
    if made:
        with (prod / "musicvideo.log").open("a", encoding="utf-8", newline="\n") as log:
            log.write(f"{now()}\tscaffold\tfrom the gold standard (read-only): {', '.join(made)}. Nothing generated.\n")
    return made
