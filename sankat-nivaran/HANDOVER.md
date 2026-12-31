# Sankat Nivaran: handover (Claude Code -> Antigravity, 2026-12-31)

Read this first. It says what exists, how it was made, and what is left. The flow guide is
[pipeline/PIPELINE.md](pipeline/PIPELINE.md). The rules are in `D:\claude_project\CLAUDE.md` / `AGENTS.md` /
`GEMINI.md`, section "Sankat Nivaran: gold standard + Gokul-style production copy".

**Before you start:** read `D:\claude_project\AGENT_WORK_BOARD.md`. Claim your task there before the first write,
and set it to DONE when you finish.

## 1. What exists now

| Item | Where | State |
|---|---|---|
| Gold standard (read-only) | `videos/01-07`, `projects/008-366`, the guides (`brand-guidelines.md`, `production-standard.md`, `seo-guide.md`, `sanskrit_pronunciation.md`, `sanskrit_quality_check.md`, `references.md`) | unchanged by production work |
| Topic 366 (Gita 4.7-8, यदा यदा हि धर्मस्य) | `projects/366-yada-yada-dharmasya/` | new draft topic, on the website |
| Production folders | `videos/01-gajendra/production/` + 50 in `projects/<topic>/production/` | text only. No music, picture or clip made |
| Pipeline code | `pipeline/` | 12 tests pass |
| Skills | `sankat-retention-loop`, `sankat-sanskrit-pronunciation` | in `~/.claude/skills/`, `D:\claude_project\.agents\skills\`, `~/.gemini/config/skills/`, and a copy in `skills/` here |
| Comparison | `../tabular.md` | Gokul Kirtan vs Sankat Nivaran |
| Git | github.com/sanamsitoula/sankat-nivaran, `main` at 79d5c28 | pushed |

The 50 topics, in this order: 366; the 12 "Upcoming" topics (008, 031, 056, 079, 111, 150, 173, 202, 237, 298, 300,
342); then one topic per theme in turn, in `projects/plan.csv` order. `python -X utf8 -m pipeline status` lists
them all.

## 2. How the pieces were made

### 2.1 The production folders (`python -m pipeline scaffold`)

Run it from `sankat-nivaran/sankat-nivaran`. For each topic, `scaffold.py` only reads the gold standard and writes
`<topic>/production/`.

| File made | Made from | How |
|---|---|---|
| `lyrics.txt` | `music/song-single.md` (videos/: `song-single.md`) | `lyrics.py` reads the ```text block. The prompt part is copied, plus VOCAL CLARITY and a NEGATIVE PROMPT. Bracket tags such as `[Intro: solo voice]` become plain `[Intro]`, and their directions move to the ARRANGEMENT MAP. `[Spoken: ..]` becomes "line N SPOKEN, not sung". It **refuses** if any sung line would differ from the gold standard |
| `scene.txt`, `scene_b.txt` | `video/song-scene-prompts.md` | `scenes.py` puts Round 1 (the person) in scene.txt and Rounds 2-3 (story, prayer) in scene_b.txt as "(repeat)". The image prompt is word for word. Camera moves (push-in, glide, zoom, pan) are removed: "camera still; the movement comes from the scene itself". Each scene gets 4 camera beats. The section comes from the scene title, or from its time within the 5-minute round |
| `reference/character_prompts.md` | the "Reference picture prompts" part of the scene prompts | word for word |
| `look.txt` | fixed text | the two styles: Indian miniature (deity, story) and documentary still (person) |
| `arr-spec.yaml` | the song prompt | tempo, voice, instruments, sections. Bars and key stay `null` until a take is chosen |
| `story.md`, `choreography_and_vsc.md` | topic README + loop maps | summary and hooks, with **TO DO** parts |
| `musicvideo.json`, `musicvideo.log` | | song state, and one log line per step |
| empty folders | | `music/ storyboard/ plan/ clips/ work/ out/ review/ reference/` |

Safety built in:
- it never overwrites a file (`--force` rebuilds);
- it refuses a folder with `out/*.mp4` (locked);
- a second run on the 50 changed nothing.

Topic 01 is different: it was built by hand earlier (as `gokul-style/sankat01_gajendra`), then moved into
`videos/01-gajendra/production/`, and its slug was renamed to `01-gajendra`. It has 24 scenes with titles and
`review/lyric_score.json`. Do not rebuild it with `--force` unless Sanam asks.

### 2.2 The checks

- `loop_check.py` uses the retention rules of `production-standard.md`: hook at 0 s, question within 10 s, no gaps,
  every question answered, a calm end (bridge only), a new beat every 40 s (story) or 90 s (mantra), no rehook used
  twice, and story questions really said in the script. **All 738 gold loop maps: 0 errors.**
- `sanskrit.py`:
  - Errors: only Devanagari is allowed, no "x2" or numbers, no broken Devanagari, and verses close to a verified line
    must match it exactly.
  - Warnings and notes: the same spacing every time, syllable-guide coverage, Hindi line length.
  - Writes `review/sanskrit_check.json` + `review/sanskrit_sheet.md` (100-point listening sheet).
  - `--take heard.txt` compares the take word by word.
  - **All 51 folders PASS:** 51 warnings, and 39 lines marked for a Sanskrit teacher.
- Verified Sanskrit lines come from the syllable table in `sanskrit_pronunciation.md` and from
  `pipeline/verified_lines.json` (Gita 4.7-8, checked 2026-12-31 against two editions).

### 2.3 The skills

Two SKILL.md files, written from the guides above, each pointing at its pipeline command:
- `sankat-retention-loop`: design the loop (7-step cycle, stages), write the loop map, `pipeline loops`, and after
  posting read real retention with `yt-retention`.
- `sankat-sanskrit-pronunciation`: writing rules, `pipeline sanskrit`, prompt rules, the take check, the 100-point
  score, and the teacher's word is final.

**Rule (Sanam, 2026-12-31):** always use both. A topic that fails either check is not sent to music.

### 2.4 Changes outside this repo (subu-os, not in this git)

- `subu/musicvideo/song.py`: `find_songs` also finds `<folder>/<topic>/production/lyrics.txt` (slug = topic folder).
- `subu/musicvideo/config.py`: a new Channel field, `unattended` (default true).
- `subu/musicvideo/batch.py`: `queue()` returns nothing when `unattended = false`.
- `config/musicvideo.toml`: channels `sankat-nivaran` (videos/) and `sankat-nivaran-drafts` (projects/), both
  `unattended = false`.
- subu-os tests: 163 pass. One old failure, `test_clip_needs_take_the_longest_shot_across_takes`, fails the same
  without these changes. Not ours; leave it.

## 3. Remaining tasks, in order

**A. Decisions only Sanam can make.** Ask him first and do nothing on these until he answers.
1. **Lyric score:** topic 01 scores 7/10. Checks 4, 7 and 8 fail: the "कौन" hook, only 2 different choruses, and a
   slow pace of about 3.6 letters a second, all gold-standard choices. `music --brief` refuses below 10. Should
   Sankat be exempted from checks 4/7/8, or should the lyrics change?
2. **Shot length:** `shot_bars = 3` (about 10.6 s, one 10 s Flow clip) or Gokul's 1 (about 2 s)?
3. **Draft scenes:** topics 008-366 have only 12 gold scenes, and the Gokul rule needs 20 or more. May new scenes be
   added to the gold standard `video/song-scene-prompts.md`?
4. **Cover style** for Sankat: there is no `tools/cover_maker.py` style yet.
5. **Music account:** which Flow Music account to use for Sankat.

**B. Topic 01 Gajendra, the model.** Steps 2-10 of PIPELINE.md, one at a time.
1. `pipeline loops 01` and `pipeline sanskrit 01`: both pass already.
2. Lyric score (blocked by A1).
3. Music: Flow Music, named account, **paid generation gate**, `audit` (vocals +1 dB over music, -14 LUFS).
   **STOP: Sanam picks the take.**
4. `pipeline sanskrit 01 --take heard.txt`, then the listening sheet scored 90+ and the Sanskrit teacher.
5. Characters: Hari (documentary) and Vishnu (miniature), free Flow image model (cost 0).
   **STOP: Sanam approves the characters and scenes.**
6. `python -m subu.musicvideo prepare 01-gajendra` (from subu-os), then clips (each clip once, clip flags, silent,
   16:9, watermark cleaned), then render, then the SEO package. **STOP: Sanam approves before posting.**

**C. After Sanam reviews topic 01.**
1. Build topics 02-07: `python -X utf8 -m pipeline scaffold 02 03 04 05 06 07`.
2. Fill the **TO DO** parts of `story.md` and `choreography_and_vsc.md` from each topic's gold story script, never
   invented.
3. Syllable guide gaps (`pipeline sanskrit <topic>` warnings): add the missing words to the gold `song-single.md`,
   with Sanam's OK, then `scaffold <topic> --force` (never on a locked folder).
4. 39 teacher-check lines: list them for Sanam's Sanskrit checker. Add a line to `verified_lines.json` only after it
   is checked in two printed editions, with the source and date.
5. Then the 50 draft topics, one at a time, in the same steps as topic 01.
6. More topics later: `python -X utf8 -m pipeline scaffold --batch N` picks the next ones.

## 4. Commands

```bash
# from D:\claude_project\sankat-nivaran\sankat-nivaran
python -X utf8 -m pipeline status                 # every folder, scene count, next step
python -X utf8 -m pipeline loops [<topic>] [-v]   # retention loop
python -X utf8 -m pipeline sanskrit <topic> [--take heard.txt]
python -X utf8 -m pipeline scaffold <topic>... | --batch N [--force]
python -X utf8 -m pytest pipeline -q -p no:cacheprovider
python -X utf8 website/build/build_site.py && python -X utf8 website/build/check_site.py   # site: 390 pages, 0 problems
# from D:\claude_project\subu-os
python -X utf8 -m subu.musicvideo status          # shows 01-gajendra and the 50 topic slugs
```

A topic can be named by number (`008`) or by folder (`008-dhruva-stepmother`). Always use `-X utf8` on Windows.

## 5. Never

- Change a gold-standard file without Sanam's OK, or change it only in `production/`.
- Write into a folder whose `out/` has a video.
- Generate anything without the paid generation gate, the named account and Sanam's yes.
- Use a zoom/pan/still-pan clip, or show crying.
- Change a mantra's words or "fix" joined Sanskrit.
- Post anything without the account check and Sanam's yes.
