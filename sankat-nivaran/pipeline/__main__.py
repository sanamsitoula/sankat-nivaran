"""python -m pipeline <command>   (run from the sankat-nivaran/sankat-nivaran folder)

  scaffold <topic>... | --batch N     build <topic>/production/ from the gold standard (never overwrites)
  loops [<topic>...]                  retention-loop check of the gold-standard *-loop-map.json files
  sanskrit <topic> [--take FILE]      Sanskrit text check; writes production/review/sanskrit_sheet.md;
                                      --take compares a transcript of the take word by word
  status                              every production folder and the step it is on
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from pipeline import lyrics, loop_check, sanskrit, scaffold
from pipeline.topics import all_topics, pick_batch

REPO = Path(__file__).resolve().parent.parent


def _topics(names: list[str]) -> list:
    known = all_topics(REPO)
    out = []
    for name in names:
        match = known.get(name) or next((t for d, t in known.items() if d.startswith(name + "-") or t.no == name), None)
        if not match:
            raise SystemExit(f"unknown topic: {name}")
        out.append(match)
    return out


def cmd_scaffold(args: argparse.Namespace) -> int:
    names = args.topics or pick_batch(REPO, args.batch)
    failed = 0
    for topic in _topics(names):
        try:
            made = scaffold.build(topic, force=args.force)
            print(f"{topic.dir}: {len(made)} file(s) written" if made else f"{topic.dir}: already there, kept")
        except (PermissionError, lyrics.LyricsError, ValueError, OSError) as exc:
            failed += 1
            print(f"{topic.dir}: NOT BUILT: {exc}")
    return 1 if failed else 0


def cmd_loops(args: argparse.Namespace) -> int:
    topics = _topics(args.topics) if args.topics else sorted(all_topics(REPO).values(), key=lambda t: t.dir)
    bad = 0
    for topic in topics:
        for report in loop_check.check_topic(topic.folder):
            if report.errors or args.verbose:
                print(f"{topic.dir}/{report.file}: {'OK' if report.ok else 'FAIL'}")
                for line in report.errors:
                    print(f"  ERROR {line}")
                for line in report.warnings if args.verbose else []:
                    print(f"  warn  {line}")
            bad += not report.ok
    print(f"{bad} loop map(s) with errors")
    return 1 if bad else 0


def cmd_sanskrit(args: argparse.Namespace) -> int:
    topic = _topics([args.topic])[0]
    song = lyrics.read_prompt(topic.gold("song-single.md").read_text(encoding="utf-8"))
    lyric_file = topic.production / "lyrics.txt"
    text = lyric_file.read_text(encoding="utf-8") if lyric_file.is_file() else "FULL LYRICS\n" + song.lyrics
    report = sanskrit.check(text, REPO, song.guide, song.sanskrit_hint, (song.minutes or 5) * 60)
    gold = lyrics.sung_lines(song.lyrics)
    if lyric_file.is_file() and lyrics.sung_lines(text.split("FULL LYRICS", 1)[-1]) != gold:
        report.errors.append("production lyrics.txt no longer matches the gold-standard sung lines")
    result = report.as_dict()
    if args.take:
        result["take"] = sanskrit.compare_take(text, Path(args.take).read_text(encoding="utf-8"))
    if topic.production.is_dir() and not scaffold.locked(topic):
        review = topic.production / "review"
        review.mkdir(exist_ok=True)
        (review / "sanskrit_check.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                                                    encoding="utf-8")
        (review / "sanskrit_sheet.md").write_text(sanskrit.sheet(report, song.title), encoding="utf-8")
    for key in ("errors", "warnings", "notes"):
        for line in result[key]:
            print(f"{key[:-1].upper():8} {line}")
    if args.take:
        print(f"take: {len(result['take']['changes'])} word difference(s)")
    print("PASS" if report.ok else "FAIL")
    return 0 if report.ok and (not args.take or result["take"]["ok"]) else 1


MIN_SCENES = 20
STEPS = (("music", "music/*.wav"), ("characters", "reference/character.jpg"), ("plan", "plan/*.shots.json"),
         ("clips", "clips/*/*.mp4"), ("video", "out/*.mp4"))


def cmd_status(_: argparse.Namespace) -> int:
    rows = 0
    for topic in sorted(all_topics(REPO).values(), key=lambda t: t.dir):
        if not (topic.production / "lyrics.txt").is_file():
            continue
        rows += 1
        done = [name for name, pattern in STEPS if any(topic.production.glob(pattern))]
        next_step = next((name for name, _ in STEPS if name not in done), "finished")
        count = sum((topic.production / name).read_text(encoding="utf-8").count("\n## SCENE ")
                    for name in ("scene.txt", "scene_b.txt") if (topic.production / name).is_file())
        short = " (fewer than 20 scenes)" if count < MIN_SCENES else ""
        print(f"{topic.dir:32} scenes {count:3}{short:22} done: {', '.join(done) or 'text only':24} next: {next_step}")
    print(f"{rows} production folder(s)")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m pipeline", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("scaffold")
    p.add_argument("topics", nargs="*")
    p.add_argument("--batch", type=int, default=0)
    p.add_argument("--force", action="store_true", help="rebuild files already made (never a locked folder)")
    p.set_defaults(run=cmd_scaffold)
    p = sub.add_parser("loops")
    p.add_argument("topics", nargs="*")
    p.add_argument("-v", "--verbose", action="store_true")
    p.set_defaults(run=cmd_loops)
    p = sub.add_parser("sanskrit")
    p.add_argument("topic")
    p.add_argument("--take", help="a transcript (text file) of the generated take")
    p.set_defaults(run=cmd_sanskrit)
    sub.add_parser("status").set_defaults(run=cmd_status)
    args = parser.parse_args(argv)
    if args.cmd == "scaffold" and not args.topics and args.batch < 1:
        parser.error("give topic folders or --batch N")
    return args.run(args)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
