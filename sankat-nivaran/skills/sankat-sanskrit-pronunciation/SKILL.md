---
name: sankat-sanskrit-pronunciation
description: Make Sanskrit mantras and verses in a Sankat Nivaran song correct and clearly sung - spelling checked against verified editions, syllable guide, prompt rules, then the take checked word by word and scored by ear (100 points). Use before every music generation of a Sankat song and after every take. Triggers - Sanskrit, mantra, shloka, pronunciation, ण न, visarga, "is the mantra correct", listening sheet, Sankat lyrics.
---

# Sankat Nivaran Sanskrit pronunciation

Rules: `sankat-nivaran/sankat-nivaran/sanskrit_pronunciation.md` (how to write and sing it) and
`sanskrit_quality_check.md` (how to check it). Checker: `pipeline/sanskrit.py`. Verified lines:
`pipeline/verified_lines.json` and the syllable table in the guide.

## 1. Write the lines (gold standard)

- **Spelling:** write joins as the text has them (नारायणाखिलगुरो) and keep ॐ. The Sankat guide wins over the Gokul
  word-by-word rule (Sanam, 2026-12-31).
- **Vowels:** a short vowel gets 1 beat and a long vowel 2.
- **Letters to keep apart:** ण from न, त from ट; the breath letters ख थ ध भ get clear breath.
- **Marks:** sing halant, avagraha, anusvara (ं) and visarga (ः) as the guide says.
- **Only Devanagari** in the lyrics. Write every repeat out in full: no "x2", no numbers.
- **Syllable guide** in the prompt for every Sanskrit word, marked "SYLLABLE GUIDE, DO NOT SING THIS PART".
- **Never change a mantra's words.** A verse is checked in two printed editions before use. Add it to
  `verified_lines.json` with its source and date.

## 2. Check on paper (before music, must PASS)

From `D:\claude_project\sankat-nivaran\sankat-nivaran`:
```bash
python -X utf8 -m pipeline sanskrit <topic>
```
- **Errors:**
  - Latin letters;
  - a repeat written as "x2" or a number;
  - broken Devanagari (two vowel signs, a vowel sign at the start of a word or after a halant, a hidden joiner);
  - a line close to a verified verse but spelled differently;
  - production lyrics that no longer match the gold standard.
- **Warnings:**
  - the same line spaced differently;
  - a Sanskrit word missing from the syllable guide;
  - a Hindi line longer than 8 words.
- **Notes:** lines not in the verified list go to a Sanskrit teacher.
- **Output:** writes `production/review/sanskrit_check.json` and `sanskrit_sheet.md`.

## 3. The prompt asks for clear singing

- One mature Indian voice, dry and close, louder than every instrument.
- One word per beat in the Sanskrit lines, a breath between lines and never inside a word.
- The negative prompt includes: rushed vocals, slurred words, mumbled Sanskrit, swallowed syllables, English accent.

## 4. Check the take (after music)

1. Write down what is actually heard in the take (by ear or a transcript) in `heard.txt`.
2. `python -X utf8 -m pipeline sanskrit <topic> --take heard.txt`: every missing, added or changed word.
3. Fill in `review/sanskrit_sheet.md` by ear, line by line.
4. Score it out of 100:
   - words 25, vowels 15, त/ट and न/ण 15, breath 10, joins 10, ं/ः 10, natural voice 10, music 5;
   - 90+: send it to the Sanskrit checker; 75-89: redo the weak lines; below 75: make a new take.
5. Any word that cannot be understood fails the take, whatever the score.

No script can hear ण from न, vowel length or a visarga. The listening sheet and the Sanskrit teacher's decision are
final.
