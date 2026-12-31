# Sankat Nivaran production pipeline

From a gold-standard topic to a finished video, with the Gokul Kirtan music-video pipeline. The retention loop and
Sanskrit pronunciation are checked by script at fixed points.

## 1. Where things are

The gold-standard files are **read-only**. Production work goes in a `production/` folder inside the same topic folder.

```
sankat-nivaran/sankat-nivaran/
├── videos/01-gajendra/            gold standard (topics 01-07, full set)
│   └── production/                Gokul-style song folder (topic 01 is the model)
├── projects/008-dhruva-stepmother/  gold standard draft (topics 008-366)
│   ├── music/ story/ video/ seo/ thumbnail/ README.md references.md
│   └── production/                Gokul-style song folder, built by the scaffold
└── pipeline/                      this code
    ├── __main__.py                python -m pipeline <command>
    ├── scaffold.py                gold standard -> production/ (never overwrites)
    ├── lyrics.py                  song-single.md -> lyrics.txt (sung words unchanged)
    ├── scenes.py                  song-scene-prompts.md -> scene.txt + scene_b.txt
    ├── loop_check.py              retention-loop checker for *-loop-map.json
    ├── sanskrit.py                Sanskrit text check, take check, listening sheet
    ├── verified_lines.json        Sanskrit lines checked in two printed editions
    ├── topics.py                  topic list, from the website's own data
    └── test_pipeline.py           python -m pytest pipeline
```

Each `production/` folder:

| File or folder | What it holds |
|---|---|
| `lyrics.txt` | Music brief and the exact lyrics, with standard section tags only. Directions are in the ARRANGEMENT MAP |
| `scene.txt` | Round 1 scenes (the person), 4 camera beats each |
| `scene_b.txt` | Rounds 2 and 3 scenes (the story, the prayer), marked (repeat) |
| `look.txt` | The render style added to every prompt |
| `arr-spec.yaml` | Tempo, sections, textures and loudness; bars are filled in from the chosen take |
| `story.md`, `choreography_and_vsc.md` | Story summary and the hook, gestures and content ladder. TO DO parts are filled in later |
| `reference/character_prompts.md` | Character picture prompts, word for word from the gold standard |
| `musicvideo.json`, `musicvideo.log` | The song's state, and one log line per step |
| `music/` `storyboard/` `plan/` `clips/` `work/` `review/` `out/` | Empty until each step runs. A video in `out/` locks the folder |

In subu-os, the song's name is its topic folder name, for example `008-dhruva-stepmother`. Its channel is
`sankat-nivaran` for videos/ and `sankat-nivaran-drafts` for projects/. Both are set to `unattended = false`, so the
batch never runs them on its own.

## 2. The flow: one topic, step by step

Run the `python -m pipeline` commands from `sankat-nivaran/sankat-nivaran`. Run the `python -m subu.musicvideo`
commands from `D:\claude_project\subu-os`.

| # | Step | Command | Check that must pass | Stop for Sanam |
|---|---|---|---|---|
| 0 | Gold standard ready | edit `videos/` or `projects/` first | `python -m pipeline loops <topic>`: every question is answered, the main question comes within 10 s, no gaps between beats | |
| 1 | Production folder | `python -m pipeline scaffold <topic>` | the sung lines are identical to the gold standard (refuses otherwise) | |
| 2 | Sanskrit, on paper | `python -m pipeline sanskrit <topic>` | no errors; each note goes to a Sanskrit teacher; writes `review/sanskrit_sheet.md` | |
| 3 | Lyric score | `python -m subu.musicvideo.lyric_score <topic>` | see "Open points" (checks 4, 7, 8) | |
| 4 | Music | `python -m subu.musicvideo music <topic> --brief production/lyrics.txt` (paid generation gate, named account) | `audit <topic>`: vocals at least +1 dB over the music, -14 LUFS | **Sanam picks the take** |
| 5 | Sanskrit, by ear | write what you hear in the take to a text file, then `python -m pipeline sanskrit <topic> --take heard.txt` | no word missing, added or changed; then fill in the listening sheet by ear (score 90+) | Sanskrit teacher's decision is final |
| 6 | Characters | `reference/character_prompts.md` in Flow's free image model (cost 0) | the same faces; style named first | **Sanam approves the characters and scenes** |
| 7 | Shot plan | `python -m subu.musicvideo prepare <topic>` | at least 20 scenes; no clip shown twice beyond the 30% reuse rule | |
| 8 | Clips | VidoGrid or Flow scripts, the account Sanam names | one real clip per shot, silent, 16:9, a clip flag for each, watermark cleaned | |
| 9 | Render | `python -m subu.musicvideo render <topic> --generator <gen>` | 1920x1080, length, loudness, a frame from every second | |
| 10 | Package | from `seo/upload-details.md`, covers | thumbnail rules, SEO package | **Sanam approves before posting** |

`python -m pipeline status` lists every production folder, what is done and the next step.

## 3. The retention loop (what `loops` checks)

From `production-standard.md` and `brand-guidelines.md`. A loop map is a timed list of beats. Each beat has a
stage (hook, curiosity, payoff, rehook, final), a line, the questions it opens and the questions it closes.

| Rule | Checked as | Error or warning |
|---|---|---|
| First picture and question at once | the first beat is the hook and starts at 0 s; a question opens within 10 s | error |
| Continuous timeline | each beat starts where the one before it ends; the last ends at `duration` | error |
| Every question is answered | everything opened is closed later; only the `bridge` (the next video) may stay open | error |
| Nothing is closed before it opens | `closes` names only open questions | error |
| The ending stays calm | the final beat opens nothing new except the bridge | error |
| Something new often enough | story: every 40 s at most; mantra: every 90 s at most | warning |
| Rehooks are not reused | no rehook line is used twice | warning |
| The question is really said | each Devanagari question in a story map appears in its script | error |

All 738 gold-standard loop maps pass (2026-12-31). A new or changed map is checked again before step 1.

## 4. Sanskrit pronunciation (what `sanskrit` checks)

From `sanskrit_pronunciation.md` and `sanskrit_quality_check.md`.

| Check | Why |
|---|---|
| Only Devanagari in the sung lines | Flow Music sings Latin letters with an English accent |
| Every repeat written out, no "x2" or numbers | the generator sings what is written, not what is meant |
| No broken Devanagari: two vowel signs, a word starting with a vowel sign, a vowel sign after a halant, a hidden joiner | typing errors change the sound |
| The same line is spelled and spaced the same way every time | one spelling, one sound |
| Lines close to a verified line must match it exactly | a misspelled verse is an error (e.g. ग्लानिर्भवती for ग्लानिर्भवति) |
| Lines not in the verified list are noted | a Sanskrit teacher checks them before music |
| Every Sanskrit word has a syllable guide | a warning when the guide skips a word |
| Hindi lines at most about 8 words | clear, unhurried singing |
| Take check (`--take`) | word-by-word difference between the lyrics and what was heard |

The joins and ॐ are kept as the Sankat guide writes them (Sanam, 2026-12-31). No script can hear ण from न, a long
vowel from a short one, or a visarga. That is why the listening sheet and the Sanskrit teacher are part of the
flow. Verified lines come from the guide's syllable table and from `verified_lines.json`. Add a line there only
after it has been checked in two printed editions, and write down where.

## 5. Decisions (Sanam, 2026-12-31)

| Point | Decision |
|---|---|
| Place | `production/` inside each topic folder, not a separate folder |
| Order | Topic 01 is the model. 50 more topics have their folder (366, the 12 "Upcoming" topics, then one topic per theme in turn) and are finished later |
| Sanskrit | The Sankat pronunciation guide wins: joined words and ॐ stay |
| Camera | No zoom, pan, push-in or glide; the movement comes from inside the picture |
| Emotion | Quiet, dignified sadness in the problem scenes; no crying; every video ends in peace |
| Pipeline | Its own channels in `subu-os/config/musicvideo.toml`, never unattended; the Gokul settings are unchanged |

## 6. Open points (not yet decided)

| Point | Gokul | Sankat now |
|---|---|---|
| Lyric score | must be 10/10 | topic 01 scores 7/10: the gold-standard "तब कौन सुनेगा?" hook (check 4), only 2 different choruses (check 7), slow pace of about 3.6 sung letters a second (check 8). Exempt Sankat, or change the lyrics? |
| Shot length | `shot_bars = 1` (about 2 s) | `shot_bars = 3` (about 10.6 s at 68 BPM, one 10 s Flow clip) |
| Scenes | 20+ | topics 01-07 have 24 scenes. Drafts 008-366 have 12 in their gold standard: add more to the gold standard before step 7 |
| Cover style | style A / B | the gold-standard thumbnail rules; no `cover_maker` style for Sankat yet |

## 7. Rules that still apply

The paid generation gate, free tools only, the named account only, clip status flags, each clip once, no still-pan
clips, vocals louder than music, one voice at a time, AI watermark cleaning and AI disclosure, locked folders once
`out/*.mp4` exists, the account check before every upload, and Sanam's yes before anything is posted.
