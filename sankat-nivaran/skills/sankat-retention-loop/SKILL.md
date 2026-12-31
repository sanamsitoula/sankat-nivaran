---
name: sankat-retention-loop
description: Design and check the retention loop of a Sankat Nivaran video (story or mantra bhajan) - hook, questions opened and answered, rehooks, calm ending, bridge to the next video. Use when writing or changing a Sankat script, song, loop map (*-loop-map.json) or production folder, and before any music is made. Triggers - retention, hook, loop map, "will people keep watching", rehook, pacing, Sankat story script.
---

# Sankat Nivaran retention loop

Rules come from `sankat-nivaran/sankat-nivaran/production-standard.md` and `brand-guidelines.md`. The checker is
`sankat-nivaran/sankat-nivaran/pipeline/loop_check.py`. Full flow: `pipeline/PIPELINE.md`.

## 1. Design the loop (before writing)

The 7-step cycle: Recognise -> Question -> Connect -> Reveal -> Deepen -> Experience -> Reward.

| Stage | What it does |
|---|---|
| hook | First picture and line at 0 s, inside the problem. No logo, greeting or title card |
| curiosity | Opens a question the viewer wants answered |
| rehook | A new question or detail. Story: every 20-40 s. Mantra video: a new verse, voice or picture every 45-90 s |
| payoff | Answers a question that was opened before |
| final | Calm ending in peace. Opens nothing new except the bridge (the next video) |

- Ask the main question within the first ~10 s.
- Every question opened is answered. Only the bridge may stay open.
- Never reuse a rehook line.
- Mantra video: one 5-minute song played 3 times (the person / the story / the prayer, about 15 min). There is no
  riser, bass drop or cliffhanger inside a mantra.
- Never invent fear, promises of cures or fake testimonials to hold attention.

## 2. Write the loop map

`<topic>/.../<name>-loop-map.json`:
```json
{"format": "long|calm", "duration": 403, "bridge": ["next-topic"],
 "beats": [{"start": 0, "end": 26, "stage": "hook", "line": "...", "opens": ["call"], "closes": []}]}
```
`long` is a story video and `calm` is a mantra video. Beats must touch: each one starts where the one before it ends.

## 3. Check it (must pass before music)

From `D:\claude_project\sankat-nivaran\sankat-nivaran`:
```bash
python -X utf8 -m pipeline loops <topic>        # one topic, e.g. 008 or 01-gajendra
python -X utf8 -m pipeline loops -v             # every topic, with warnings
```
- **Errors:** no hook at 0 s, main question after 10 s, a gap or overlap, a question never answered, a question
  closed before it opens, a new question at the end, or a question in the map that the script never says.
- **Warnings:** too long with nothing new, a rehook used twice, a bridge not left open.

Fix errors in the gold standard first (`videos/` or `projects/`), then rebuild production with
`python -m pipeline scaffold <topic> --force`. A folder with `out/*.mp4` is locked.

## 4. After posting

Read the real audience-retention graph with the `yt-retention` skill (Studio CSV). The drops show which beats to
change in the next topic. Never guess numbers.
