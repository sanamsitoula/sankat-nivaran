# Gokul Kirtan "Suraj Dada" vs Sankat Nivaran: differences only

Date: 2026-12-31. Read-only comparison; nothing in either project was changed.

## Folders compared (5 + 5)

| Gokul Kirtan (`D:\claude_project\gokulkritan\`) | Sankat Nivaran (`D:\claude_project\sankat-nivaran\sankat-nivaran\`) |
|---|---|
| `festival_surajdada` (original, 94 scenes, rendered 419 s) | `videos/01-gajendra` (most complete topic, 13 files) |
| `festival_surajdada_v2` (short, 24 scenes, rendered 184 s) | `videos/05-hanuman` (7 files, no mantra/episode) |
| `festival_surajdadab` (fixed copy, 93 shots, 413 s) | `videos/06-krishna` (4 files, older naming) |
| `festival_surajdadac` (final copy, 91 shots, 413 s, posted) | `projects/008-dhruva-stepmother` (draft, sub-folders) |
| `kb37_suraj_aam_hanuman` (Surya + Hanuman story song) | `projects/017-kaliya-dance` (draft, same layout as 008) |

## 1. What each project is

| Point | Gokul Kirtan, Suraj Dada | Sankat Nivaran |
|---|---|---|
| Audience | Children 2-10, Made for Kids | Adults with a life problem (loneliness, insult, fear) |
| Idea per video | One festival or deity, one moral (Makar Sankranti: gratitude, sharing) | One human problem → one mantra → one scripture story |
| Video types | One animated music video (+ Shorts cut from it) | Three per topic: A mantra bhajan (~15-17 min), B story episode (~6-7 min), single song (~5 min) |
| Stage reached | Finished: music, 265 clips, rendered 1920x1080 video, covers, posted | Text only: "No song, voice, picture or video has been made yet" |
| Number of items | 4 versions of one song | 7 full topics + 358 draft topics (365 plan in `plan.csv`) |

## 2. Files present in one and missing in the other

| File / folder type | Gokul Suraj Dada | Sankat Nivaran |
|---|---|---|
| Lyrics + music brief | `lyrics.txt` (brief, genre, BPM, key, negative prompt, lyrics in one file) | `song-single.md` / `music/song-single.md` (one copy-paste prompt with syllable guide) |
| Mantra script (long chant, 108 jaap, stotra) | **Missing** | `mantra-script.md` (01-04 only) |
| Story script with a real-life human opening | **Missing** (kb37 has `story.md` = kids story + scripture, no human opening) | `story-script.md`, `episode.md` (made-up person, e.g. Hari 62) |
| Scene list | `scene.txt` (24 or 94 scenes, IMAGE+VIDEO prompt, CAMERA, ANIMATION) | `song-scene-prompts.md` + `shot-prompts.md` (song and story separate) |
| Global look / style lock | `look.txt` (not in `_v2`) | Inside `brand-guidelines.md` and each prompt |
| Retention / loop map (hook, rehook, curiosity beats) | **Missing** | `*-loop-map.json` (song, story, mantra, episode) |
| Choreography + virality plan (V-S-C, 5-asset ladder) | `choreography_and_vsc.md` | **Missing** |
| Music arrangement spec | `arr-spec.yaml` (kb37 only) | **Missing** |
| Music takes, stems, audits | `music/` (p1, p2, take1 .wav, `.audit.json`, `.sections.json`) | **Missing** (no audio yet) |
| Character reference image | `reference/character.jpg`, `ref/` | **Missing** (only a text prompt for the reference sheet) |
| Storyboard stills | `storyboard/` (b, c, kb37) | **Missing** |
| Generated video clips | `clips/vidogrid/` (44 to 268 clips) | **Missing** |
| Shot plan | `plan/take1.shots.json` | **Missing** |
| Render work files + final video | `work/`, `out/*.mp4` | **Missing** |
| Run log | `musicvideo.log`, `musicvideo.json` | **Missing** (git history instead) |
| Review / lyric score | `review/events.jsonl`, `lyric_score.json` (kb37 only) | **Missing** |
| Sources / scripture check | Short "scripture and tradition" list in kb37 `story.md`; none in festival folders | `references.md` per topic, with link, label (शास्त्र / our own) and check status |
| Subtitles | **Missing** | `subtitles-hindi.srt`, `subtitles-english.srt` (01 only) |
| Upload text (titles, description, tags) | Outside the song folder: `publish_assets/<song>/seo/` (YouTube, FB, IG, TikTok, one file each, JSON + TXT) | Inside the topic: `upload-details.md` / `seo/upload-details.md` (all platforms in one file, 2-3 test titles) |
| Thumbnail | Made images: `covers/gokul/<song>/` (youtube, reel, tiktok, wide, sheet) + `covers_src/` | Text only: `thumbnail.md` / inside `upload-details.md` (words, layout, colours, image prompt) |
| Posting record | `publish_assets/<song>/` `yt_done.jsonl`, `fb_done.jsonl`, `tt_done.jsonl`, `posted.jsonl` | **Missing** |
| Per-topic README / index | **Missing** | `README.md` per project topic (008, 017) |
| Channel-level guides beside the topics | Spread over `CLAUDE.md`, `new_seo_guide.md`, `channel_settings_seo.md`, `brand/` | One set: `brand-guidelines.md`, `production-standard.md`, `seo-guide.md`, `channel-setup.md`, `sanskrit_pronunciation.md`, `sanskrit_quality_check.md` |
| Website | **Missing** | `website/` build + `docs/` (389 pages) |
| Logo files | `brand/logo.png`, exit card | `logo/` (banner, profile, symbol.svg, watermark, wordmark) |

## 3. Differences inside the 5 folders of each project

| Gokul folder | What differs | Sankat folder | What differs |
|---|---|---|---|
| `festival_surajdada` | 94 scenes, 268 clips, `look.txt`, no storyboard; locked | `01-gajendra` | Full set: mantra, episode, story, song, 4 loop maps, 2 subtitle files |
| `festival_surajdada_v2` | Only 24 scenes, 44 clips, no `look.txt`, no `ref/` | `05-hanuman` | Song + story only; no mantra script, no episode |
| `festival_surajdadab` | Adds `storyboard/`, `covers_src/`, `work/`; 6 scenes remade | `06-krishna` | Old naming: `script.md`, `scene-prompts.md`, `loop-map.json` |
| `festival_surajdadac` | Same as b minus scenes 25 and 72; the posted version | `008-dhruva-stepmother` | New layout: `music/ story/ video/ thumbnail/ seo/` sub-folders + README |
| `kb37_suraj_aam_hanuman` | Has `story.md`, `arr-spec.yaml`, `review/`, `vidogrid/`; no `look.txt`, no choreography file | `017-kaliya-dance` | Same layout as 008 (draft) |

## 4. Style differences

| Point | Gokul Suraj Dada | Sankat Nivaran |
|---|---|---|
| Picture style | Bright Pixar-style 3D cartoon, sunny village, kites, cow Golu | Hand-painted Indian miniature / watercolour (deity); photoreal documentary still (human story) |
| Colours | Saffron `#E6500A` badge, golden yellows | Indigo `#1B1F4B` + copper `#E8954A` + ivory `#FFF4E0` |
| Cast | Recurring kids Aarav, Gauri, Madhav + Surya Dev | One made-up adult per topic (Hari 62, Rohit) + the deity/story figure |
| Music | Festive folk-pop, 112 BPM, C major, dholak/dhol, boy lead + kids choir | Slow bhajan, about 68 BPM, tanpura/bansuri/soft tabla, mature solo voice |
| Language | Simple Hindi lyrics, mixed Hindi + Roman title with emoji | Hindi + Sanskrit verses, plain Hindi titles framed as a question ("अकेलापन महसूस हो?") |
| Title shape | `☀️ सूरज दादा, धूप खिलाओ! \| Makar Sankranti & Pongal Kids Bhajan (...)` | `<problem question> सुनें <mantra> भजन \| <mantra>`, 2-3 titles to test |
| Hook | Visual surprise in 0-3 s (kite, sun bursts out) | Human line or question in the first seconds ("दो कप चाय बनाई...") |
| Care line | Kids-safe, happy faces, no crying | "Not a promise, not a replacement for a doctor"; made-up person never shown as a testimonial |
| File format | Plain `.txt` + JSON, emoji headings, mostly English direction | Markdown with tables and links between files, British English + Hindi |

## 5. In short

| Gokul Suraj Dada has, Sankat lacks | Sankat Nivaran has, Gokul Suraj Dada lacks |
|---|---|
| Real music, clips, rendered video, covers, posting logs | Scripture sources with check status (`references.md`) |
| Choreography + Shorts ladder plan | Loop / retention maps for every video |
| Shot plan and render pipeline (`plan/`, `work/`, `out/`) | Three video types per topic (mantra, story, song) |
| Per-platform SEO files (JSON + TXT) | Subtitles (Hindi + English) |
| Character reference image and storyboard stills | Per-topic README and one clean folder layout (`music/ story/ video/ thumbnail/ seo/`) |
| Run log of every step | A 365-topic plan and a built website |
