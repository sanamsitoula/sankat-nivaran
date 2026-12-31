"""Gold-standard song prompt (`song-single.md`) -> production `lyrics.txt` in the music-video pipeline's format.

The sung words never change. Only the stage directions move out of the [brackets] into an ARRANGEMENT MAP,
because Flow Music sings anything in brackets that is not a plain section name.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

DEVANAGARI = re.compile("[ऀ-ॿ]")
TAG = re.compile(r"^\s*\[(?P<body>[^\]]+)\]\s*$")
PROMPT_BLOCK = re.compile(r"```text\n(?P<body>.+?)\n```", re.S)
BRACKET_RULE = "Text in [brackets] is direction only: never sing it. "
EXTRA_NEGATIVE = ("buried vocals, music louder than the voice, mumbled words, swallowed syllables, rushed vocals, "
                  "slurred words, overlapping lyrics, two voices at once")
VOCAL_CLARITY = ("VOCAL CLARITY: lead voice in front of the mix, dry and close, clearly louder than every instrument "
                 "in every section; instruments soft under the singing, filling only the gaps between lines. "
                 "Strictly ONE voice or one clean unison at a time: no overlapping lines. Unhurried, one word per "
                 "beat in the Sanskrit lines.")


class LyricsError(ValueError):
    """The song prompt cannot be read or converted without changing a sung word."""


@dataclass
class SongPrompt:
    title: str
    prompt: str                       # the text before "LYRICS:"
    lyrics: str                       # the gold-standard lyric block, with its direction tags
    tempo: int | None
    minutes: float | None
    sanskrit_hint: str                # the "SANSKRIT line(s): ..." sentence
    guide: dict[str, str] = field(default_factory=dict)   # syllable guide: word or line -> how to say it


def sung_lines(text: str) -> list[str]:
    """Every sung (Devanagari, non-tag) line, in order."""
    return [line.strip() for line in text.splitlines()
            if DEVANAGARI.search(line) and not TAG.match(line)]


def read_prompt(markdown: str) -> SongPrompt:
    block = PROMPT_BLOCK.search(markdown)
    if not block or "LYRICS:" not in block.group("body"):
        raise LyricsError("no ```text block with a LYRICS: part")
    prompt, lyric_text = block.group("body").split("LYRICS:", 1)
    heading = re.search(r"(?m)^#\s+.*?:\s*(?P<title>.+)$", markdown)
    tempo = re.search(r"about (\d+) BPM", prompt)
    minutes = re.search(r"about (\d+(?:\.\d+)?) minutes", prompt)
    hint = re.search(r"SANSKRIT lines?:\s*(.+)", prompt)
    guide: dict[str, str] = {}
    guide_part = re.search(r"SYLLABLE GUIDE[^\n]*\n(?P<g>.+?)\n\n", prompt, re.S)
    if guide_part:
        for line in guide_part.group("g").splitlines():
            if "=" in line:
                left, right = line.split("=", 1)
                guide[left.strip()] = right.strip()
    return SongPrompt(heading.group("title").strip() if heading else "", prompt.strip(), lyric_text.strip("\n"),
                      int(tempo.group(1)) if tempo else None, float(minutes.group(1)) if minutes else None,
                      hint.group(1).strip() if hint else "", guide)


def _section_for(tag: str, counts: dict[str, int], current: str) -> tuple[str | None, str, str]:
    """(new standard tag or None to stay in the current section, note kind, direction text)."""
    name, _, direction = tag.partition(":")
    low = name.lower().strip()
    direction = direction.strip()
    if "," in low and not direction:                       # "[Break, spoken: ...]" was split above; "[Intro, x]"
        low, _, direction = low.partition(",")
    if low.startswith("spoken"):
        return None, "spoken", direction or "spoken softly and clearly"
    if low.startswith("final chorus"):
        return "Final Chorus", "", direction
    if low.startswith("chorus"):
        counts["chorus"] = counts.get("chorus", 0) + 1
        return f"Chorus {counts['chorus']}", "", direction
    if low.startswith("verse"):
        number = re.search(r"\d+", low)
        counts["verse"] = int(number.group()) if number else counts.get("verse", 0) + 1
        return f"Verse {counts['verse']}", "", direction
    if low.startswith("break"):
        spoken = "spoken" in tag.lower()
        return "Bridge", "spoken" if spoken else "", direction
    if low.startswith("instrumental"):
        return "Instrumental", "", direction
    if low.startswith("chant"):
        return "Outro", "chant", direction
    if low.startswith("outro"):
        return (None if current == "Outro" else "Outro"), "outro", direction
    if low.startswith("intro"):
        return "Intro", "", direction
    raise LyricsError(f"unknown section tag: [{tag}]")


def convert(gold_lyrics: str) -> tuple[str, list[str]]:
    """(lyrics with standard tags only, arrangement-map lines). Sung lines are unchanged and in order."""
    out: list[str] = []
    notes: dict[str, list[str]] = {}
    order: list[str] = []
    counts: dict[str, int] = {}
    current, line_no, pending = "", 0, ""
    for raw in gold_lyrics.splitlines():
        tag = TAG.match(raw)
        if not tag:
            if DEVANAGARI.search(raw):
                line_no += 1
                if pending:
                    notes.setdefault(current, []).append(f"line {line_no} {pending}")
                    pending = ""
            out.append(raw.strip())
            continue
        new, kind, direction = _section_for(tag.group("body"), counts, current)
        if new:
            current, line_no = new, 0
            if out and out[-1] != "":
                out.append("")
            out.append(f"[{new}]")
            if new not in order:
                order.append(new)
        if kind == "spoken":
            pending = f"SPOKEN, not sung: {direction}"
            continue
        if kind == "outro" and not new:
            pending = f"onwards: {direction}"
            continue
        if kind == "chant":
            direction = f"the chant: {direction}" if direction else "the chant"
        if direction:
            notes.setdefault(current, []).append(direction)
    text = "\n".join(out).strip() + "\n"
    while "\n\n\n" in text:
        text = text.replace("\n\n\n", "\n\n")
    arrangement = [f"- {name}: {'; '.join(notes[name])}" for name in order if notes.get(name)]
    if sung_lines(text) != sung_lines(gold_lyrics):
        raise LyricsError("converting the tags changed the sung lines")
    return text, arrangement


def minutes_label(minutes: float | None) -> str:
    if not minutes:
        return "5:00"
    total = round(minutes * 60)
    return f"{total // 60}:{total % 60:02d}"


def brief(song: SongPrompt, topic: dict) -> str:
    """The whole production lyrics.txt."""
    lyric_text, arrangement = convert(song.lyrics)
    prompt = song.prompt.replace(BRACKET_RULE, "")
    prompt = re.sub(r"(?m)^(AVOID:.*?)\.?$", r"\1.", prompt)
    avoid = re.search(r"(?m)^AVOID:\s*(.+?)\.?$", prompt)
    negative = (avoid.group(1).rstrip(".") + ", " if avoid else "") + EXTRA_NEGATIVE
    music = re.search(r"(?m)^MUSIC:\s*(.+)$", prompt)
    return f"""🪷 {song.title} | Sankat Nivaran {topic['no']}: {topic['story']}

Core Direction

Problem: {topic['problem']}
Mantra: {topic['mantra']}
Story: {topic['story']}
Genre: {music.group(1).strip() if music else 'slow Hindi devotional bhajan'}
Tempo: {song.tempo or 68} BPM
Key: not set in the gold standard; choose a comfortable key and write it here once the take is chosen
Length: {minutes_label(song.minutes)}
Full video: the same recording three times (about 15 minutes), new pictures each round (scene.txt, scene_b.txt)

Source: made by `python -m pipeline scaffold` from the gold standard {topic['gold_song']} (read-only). Sung words are
word for word. Changed only: directions moved out of the [brackets] into the ARRANGEMENT MAP, vocal-clarity lines
added. Sanskrit spelling stays as in the Sankat pronunciation guide (Sanam, 2026-12-31).

🎧 MUSIC MASTER PROMPT

{prompt}

{VOCAL_CLARITY}

ARRANGEMENT MAP (directions only, NEVER sing these):
{chr(10).join(arrangement) if arrangement else '- none'}

NEGATIVE PROMPT
{negative}

Words in [square brackets] are section labels, never words to sing. Sing ONLY the exact Hindi and Sanskrit lines below.

🎼 FULL LYRICS

{lyric_text}"""
