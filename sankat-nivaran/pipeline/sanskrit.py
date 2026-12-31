"""Sanskrit pronunciation check for a song's lyrics, before and after the music is made.

Before: text rules from sanskrit_pronunciation.md (only Devanagari, every repeat written out, no typing errors in
the Devanagari, the same spelling every time, a syllable guide for every Sanskrit word, spelling that matches the
verified lines). After: compare a transcript of the take with the lyrics word by word.

No tool can judge ण, vowel length or visarga by ear: the listening sheet this writes is for a person, and a Sanskrit
teacher's decision is final (sanskrit_quality_check.md).
"""
from __future__ import annotations

import difflib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from pipeline.lyrics import DEVANAGARI, TAG

HERE = Path(__file__).resolve().parent
LATIN = re.compile(r"[A-Za-z]")
REPEAT_MARK = re.compile(r"(?:\bx\s*\d|×\s*\d|\d\s*x\b|\d)")
VOWEL_SIGN = "ा-ौॢॣ"
BAD_SEQUENCES = (
    (re.compile(f"[{VOWEL_SIGN}][{VOWEL_SIGN}]"), "two vowel signs in a row"),
    (re.compile(f"(?:^|\\s)[{VOWEL_SIGN}्ंः]"), "a word starts with a vowel sign or mark"),
    (re.compile(f"्[{VOWEL_SIGN}]"), "a vowel sign after a halant"),
    (re.compile("््"), "two halants in a row"),
    (re.compile("[‌‍]"), "a hidden joiner character"),
)
HINDI_WORDS = {"है", "हैं", "में", "का", "की", "के", "को", "से", "न", "नहीं", "तुम", "मैं", "हम", "मेरी", "मेरे",
               "मेरा", "भी", "तो", "जब", "तब", "क्या", "कोई", "हो", "था", "थी", "थे", "पर", "और", "यह", "वह"}
SANSKRIT_MARKS = re.compile("ॐ|ः|ऽ|्(?:\\s|$)")
MAX_HINDI_WORDS = 8


@dataclass
class SanskritReport:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    lines: list[dict] = field(default_factory=list)       # every sung line: text, language, verified

    @property
    def ok(self) -> bool:
        return not self.errors

    def as_dict(self) -> dict:
        return {"ok": self.ok, "errors": self.errors, "warnings": self.warnings, "notes": self.notes,
                "lines": self.lines}


def squash(text: str) -> str:
    """The letters only: no spaces or dandas, for comparing spellings."""
    return re.sub(r"[\s।॥|,.?!0-9०-९]+", "", text)


def verified_lines(repo: Path) -> dict[str, str]:
    """squashed text -> where it was checked. From the guide's syllable table plus verified_lines.json."""
    found: dict[str, str] = {}
    guide = Path(repo) / "sanskrit_pronunciation.md"
    if guide.is_file():
        for row in re.findall(r"(?m)^\|\s*([^|]*)\|\s*([^|]+?)\s*\|\s*[^|]+\|\s*$", guide.read_text(encoding="utf-8")):
            text = row[1].strip()
            if re.fullmatch(r"[\u0900-\u097F\s।॥]+", text):
                found[squash(text)] = "sanskrit_pronunciation.md"
    extra = HERE / "verified_lines.json"
    if extra.is_file():
        for item in json.loads(extra.read_text(encoding="utf-8"))["lines"]:
            found[squash(item["text"])] = f"{item['source']} ({item['checked']})"
    return found


def is_sanskrit(line: str, hinted: set[str], verified: dict[str, str]) -> bool:
    key = squash(line)
    if key in verified or key in hinted:
        return True
    if verified and any(v and (v in key or key in v) and len(key) > 6 for v in verified):
        return True
    if difflib.get_close_matches(key, list(verified), n=1, cutoff=0.85):
        return True
    words = set(re.findall(r"[ऀ-ॿ]+", line))
    return bool(SANSKRIT_MARKS.search(line)) and not (words & HINDI_WORDS)


def _sung(lyrics: str) -> list[str]:
    body = lyrics.split("FULL LYRICS", 1)[-1]
    return [line.strip() for line in body.splitlines() if line.strip() and not TAG.match(line)]


def _text_checks(sung: list[str], report: SanskritReport) -> None:
    for number, line in enumerate(sung, 1):
        if LATIN.search(line):
            report.errors.append(f"line {number}: Latin letters will be sung with an accent: {line}")
        if REPEAT_MARK.search(line):
            report.errors.append(f"line {number}: write every repeat in full (no 'x2' or numbers): {line}")
        for pattern, what in BAD_SEQUENCES:
            if pattern.search(line):
                report.errors.append(f"line {number}: {what}: {line}")


def _consistency(sanskrit: list[str], report: SanskritReport) -> None:
    by_letters: dict[str, set[str]] = {}
    for line in sanskrit:
        by_letters.setdefault(squash(line), set()).add(" ".join(line.split()))
    for forms in by_letters.values():
        if len(forms) > 1:
            report.warnings.append("the same Sanskrit line is spaced in different ways: " + " / ".join(sorted(forms)))


def _against_verified(sanskrit: list[str], verified: dict[str, str], report: SanskritReport) -> None:
    for line in sorted(set(sanskrit)):
        key = squash(line)
        if key in verified or any(v in key for v in verified if len(v) > 6):
            continue
        close = difflib.get_close_matches(key, list(verified), n=1, cutoff=0.85)
        if close:
            report.errors.append(f"looks like a verified line but is spelled differently: {line} "
                                 f"(check against {verified[close[0]]})")
        else:
            report.notes.append(f"not in the verified list, a Sanskrit teacher must check it: {line}")


def _guide(sanskrit: list[str], guide: dict[str, str], report: SanskritReport) -> None:
    if not guide:
        report.warnings.append("the prompt has no SYLLABLE GUIDE")
        return
    covered = squash(" ".join(guide))
    for line in sorted(set(sanskrit)):
        for word in line.split():
            if squash(word) and squash(word) not in covered:
                report.warnings.append(f"no syllable guide for '{word}' (line: {line})")


def check(lyrics: str, repo: Path, guide: dict[str, str] | None = None, hint: str = "",
          length_s: float | None = None) -> SanskritReport:
    report = SanskritReport()
    verified = verified_lines(repo)
    hinted = {squash(part) for part in re.split(r"\s+and\s+|[.;]", hint) if DEVANAGARI.search(part)}
    sung = _sung(lyrics)
    _text_checks(sung, report)
    sanskrit = [line for line in sung if is_sanskrit(line, hinted, verified)]
    for line in sung:
        lang = "Sanskrit" if line in sanskrit else "Hindi"
        report.lines.append({"text": line, "language": lang,
                             "verified": verified.get(squash(line), "") if lang == "Sanskrit" else ""})
        if lang == "Hindi" and len(line.split()) > MAX_HINDI_WORDS:
            report.warnings.append(f"Hindi line longer than {MAX_HINDI_WORDS} words: {line}")
    _consistency(sanskrit, report)
    _against_verified(sanskrit, verified, report)
    _guide(sanskrit, guide or {}, report)
    if length_s:
        rate = sum(len(squash(line)) for line in sung) / length_s
        report.notes.append(f"pace about {rate:.1f} sung letters a second (slow mantra bhajans sit below 4)")
    return report


def compare_take(lyrics: str, transcript: str) -> dict:
    """Word-by-word difference between the lyrics and a transcript of the take (missing, added or changed)."""
    want = [w for line in _sung(lyrics) for w in re.findall(r"[ऀ-ॿ]+", line)]
    got = re.findall(r"[ऀ-ॿ]+", transcript)
    changes = []
    for op, a1, a2, b1, b2 in difflib.SequenceMatcher(a=want, b=got, autojunk=False).get_opcodes():
        if op != "equal":
            changes.append({"kind": op, "lyrics": " ".join(want[a1:a2]), "heard": " ".join(got[b1:b2]),
                            "at_word": a1 + 1})
    return {"words": len(want), "heard": len(got), "changes": changes, "ok": not changes}


def sheet(report: SanskritReport, title: str, mantra_counts: bool = True) -> str:
    """The listening sheet of sanskrit_quality_check.md, filled with this song's lines."""
    rows = "\n".join(f"| {i} | {line['text']} | {line['language']} | | |" for i, line in enumerate(report.lines, 1))
    counts = {}
    for line in report.lines:
        if line["language"] == "Sanskrit":
            counts[line["text"]] = counts.get(line["text"], 0) + 1
    count_text = ". ".join(f"{text}: {n} times" for text, n in counts.items()) if mantra_counts else ""
    return f"""# Sanskrit listening sheet: {title}

Made by `python -m pipeline sanskrit`. Rules: [quality check](../../../sanskrit_quality_check.md), [pronunciation guide](../../../sanskrit_pronunciation.md).

**File name:** ____ **Date:** ____ **Listener:** ____

## Step 1: must pass

- [ ] Every written line is sung, in the right order and the right number of times.
- [ ] No word is added, missing, changed or translated.
- [ ] No bracket direction or syllable guide is sung.
- [ ] Every Sanskrit word is correct each time it is sung.
- [ ] A person who does not know the song can write down the Hindi lines by ear.

## Step 2: every line

| No. | Line | Language | Correct? | Time and note |
|---|---|---|---|---|
{rows}

**Counts:** {count_text}

## Step 3: score

| Check | Points | Given |
|---|---|---|
| Words match the approved lyrics | 25 | |
| Short and long vowels are correct | 15 | |
| त-group and ट-group, including न and ण, are different | 15 | |
| Breath letters are clear | 10 | |
| Joined letters are fully sounded | 10 | |
| ं and ः are right for the word | 10 | |
| Voice sounds natural and Indian | 10 | |
| Music does not cover the voice | 5 | |

**Score:** ____ / 100 (90-100: send to the Sanskrit checker; 75-89: redo weak lines; below 75: make it again)
**Sanskrit checked by:** ____ **Approved:** yes / no
"""
