"""Where every topic lives and what it is about, read from the website's own lists (one source of truth)."""
from __future__ import annotations

import csv
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

PRODUCTION = "production"


@dataclass(frozen=True)
class Topic:
    no: str
    dir: str
    folder: Path              # the gold-standard topic folder
    problem: str
    mantra: str
    story: str
    theme: str
    full: bool                # topics 01-07 (videos/) have the full file set

    @property
    def production(self) -> Path:
        return self.folder / PRODUCTION

    def gold(self, name: str) -> Path:
        """A gold-standard file: videos/<dir>/<name>, or projects/<dir>/<music|video>/<name>."""
        if self.full:
            return self.folder / name
        sub = {"song-single.md": "music", "song-scene-prompts.md": "video", "song-loop-map.json": "music",
               "story-script.md": "story", "story-loop-map.json": "story", "shot-prompts.md": "video",
               "upload-details.md": "seo", "thumbnail.md": "thumbnail"}.get(name, "")
        return self.folder / sub / name

    def as_dict(self, title: str = "") -> dict:
        root = self.folder.parent.parent
        return {"no": self.no, "dir": self.dir, "problem": self.problem, "mantra": self.mantra, "story": self.story,
                "title": title or self.problem,
                "gold_song": self.gold("song-single.md").relative_to(root).as_posix(),
                "gold_scenes": self.gold("song-scene-prompts.md").relative_to(root).as_posix()}


def all_topics(repo: Path) -> dict[str, Topic]:
    """dir name -> Topic, for videos/01-07 and projects/008-..."""
    repo = Path(repo)
    found: dict[str, Topic] = {}
    sys.path.insert(0, str(repo / "website" / "build"))
    try:
        from first_seven import FIRST_SEVEN                        # noqa: PLC0415 - the site's own list
    finally:
        sys.path.pop(0)
    for t in FIRST_SEVEN:
        found[t["dir"]] = Topic(t["dir"].split("-")[0], t["dir"], repo / "videos" / t["dir"], t["problem"],
                                t["mantra"], t["story"], "full", True)
    raw = json.loads((repo / "website" / "content" / "topics.json").read_text(encoding="utf-8"))
    for t in raw:
        found[t["dir"]] = Topic(t["id"], t["dir"], repo / "projects" / t["dir"], t["problem"], t["deity"]["mantra"],
                                t["story"], t["theme"]["slug"], False)
    return found


def upcoming(repo: Path) -> list[str]:
    """The 'Upcoming: make these next' list of projects/README.md, in order."""
    text = (Path(repo) / "projects" / "README.md").read_text(encoding="utf-8")
    part = text.split("## Upcoming", 1)[-1].split("\n## ", 1)[0]
    return re.findall(r"\]\(([^/)]+)/README\.md\)", part)


def plan_order(repo: Path) -> list[str]:
    with open(Path(repo) / "projects" / "plan.csv", encoding="utf-8-sig", newline="") as handle:
        return [row["Folder"] for row in csv.DictReader(handle)]


def pick_batch(repo: Path, count: int, first: list[str] | None = None) -> list[str]:
    """`count` topic folders: the given ones, then the upcoming list, then one per theme in turn (plan order),
    so a batch never piles up one theme."""
    topics = all_topics(repo)
    chosen: list[str] = []
    for name in (first or []) + upcoming(repo):
        if name in topics and name not in chosen and not topics[name].full:
            chosen.append(name)
    by_theme: dict[str, list[str]] = {}
    for name in plan_order(repo):
        if name in topics and name not in chosen:
            by_theme.setdefault(topics[name].theme, []).append(name)
    while len(chosen) < count and any(by_theme.values()):
        for theme in sorted(by_theme):
            if by_theme[theme] and len(chosen) < count:
                chosen.append(by_theme[theme].pop(0))
    return chosen[:count]
