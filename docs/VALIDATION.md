# Validation

Checked 2 October 2026 on the v1.0.0 build. All Anki collections used were disposable and created under `build/validation/`; no personal Anki profile exists on the build machine or was opened. Machine-readable evidence is attached to the release in the guide zip: `validation-report.json` (content, audio, packages), `anki-validation.json` (native Anki), `visual-validation.json` (browser), `build-summary.json`.

## Passed

| Area | Check | Evidence |
| --- | --- | --- |
| Counts | Exactly 1,500 notes and 1,500 cards in the full package; 30 in the pilot; positions 1–1,500 in teaching order | `scripts/validate.py` (38 checks, all pass); native import counts |
| Identity | Unique entry IDs; GUIDs from IDs; deck/model/preset IDs 1938215001–1938215003, distinct from the alphabet deck's 1930710621–1930710623 | validate.py, pytest |
| Duplicates | No duplicate targets except five labelled homograph senses with distinct meanings (ผม#hair, ที่#which, คืน#return, ใต้#south, ถูก#passive) | validate.py |
| Fields | No empty required field in any note; target highlighted in every sentence; tokens join exactly to the sentence | validate.py |
| Vocabulary rule | After position 100, **1,400 of 1,400 examples (100%) introduce only the target**; every token is a deck word or an allowlisted name; no adjacent tokens spell a deck headword; no sentence mixes male and female speaker markers. The one exception in the introduction is card 1, สวัสดีครับ, where ครับ is card 2 (glossed on the answer) | `scripts/check_entries.py`, validate.py |
| Example length | 5.2 words on average (3.9 in the first 100), at most 10 | build data |
| Pronunciation | Paiboon, RTGS and IPA for all 1,500 headwords (14 composed from Wiktionary parts, e.g. วันจันทร์ = วัน + จันทร์); 2,378 syllables, tone count = syllable count; every syllable's Wiktionary tone is reproduced by the class/live-dead/length/tone-mark rules on the written syllable (1,992) or on Wiktionary's respelling (386, shown as "Read as" on 160 cards) | validate.py, 46 pytest tests with independently specified tones |
| Audio files | 3,000 references to 2,998 distinct MP3 files; every file decodes completely with ffmpeg 7.0.2 with no errors; durations 0.26–3.94 s; SHA-256 matches the manifest for every file | validate.py |
| Audio provenance | Every human clip's source text equals the card text (word) or sentence (after removing spaces and ? !); synthetic clips use only `th-TH` voices; card labels agree with the manifest | validate.py |
| Packages | ZIP integrity, media map complete, no empty media, preset in the package (3 new/day, 9,999 reviews, ascending position, order gathered, reviews first) | validate.py; `SHA256SUMS` in the release |
| Native Anki | Anki 26.09.3 backend (`anki==26.9.3` in `python:3.12-slim-bookworm`): pilot imported and all 30 cards rendered; preset "Thai From Zero 1.5K · 3 a day" applied; first new cards สวัสดี → ครับ → ค่ะ | `scripts/validate_anki.sh` |
| Card sides | Every card's front has no audio tag and no answer; every back plays word audio then sentence audio, and every referenced file and font is in the media folder | native Anki (all 1,500 cards) |
| Scheduling | A real scheduler answer on the pilot's first card created a review log | native Anki |
| Pilot → full | Importing the full package added 1,470 cards, kept the reviewed card's ID, state, due, interval, repetitions and review log, and left the remaining new cards in teaching order | native Anki |
| Re-import | Importing the full package again added nothing (no duplicates) | native Anki |
| Correction | A package with one changed field and unchanged identity updated the note and kept its scheduling | native Anki |
| Layout | All 1,500 cards, front and answer, with every collapsible section open, at 320, 390 and 1,024 px in light and dark mode: no horizontal overflow; bundled Looped, modern Thai and Latin fonts load; Thai line height ≥ 1.75; no Thai element clips overflow | `scripts/validate_visuals.py` (headless Chromium 153) |
| Contrast | WCAG AA (≥ 4.5:1) for text, muted text, accent and highlight in both themes. Lowest: light accent on panel 5.13, light muted on panel 5.25; dark muted on chip 6.88 | validate_visuals.py |
| Playback | Real browser playback of a human word (กิน), a synthetic word (ร้านกาแฟ), a Lingopolo sentence (สวัสดีครับ), a Tatoeba sentence (มี) and a synthetic sentence (ไม่ค่ะ ขอบคุณค่ะ) | validate_visuals.py |
| Guide and previews | Start Here fits at 320 and 1,024 px; the preview's search, answer toggle and dark mode work; backend-rendered native HTML displays in the browser | validate_visuals.py |
| Hand review | 50 seeded-random notes reviewed by hand, plus 50 more by an independent reviewer; fixes applied (see [SPOT_CHECK.md](SPOT_CHECK.md)) | docs/SPOT_CHECK.md |

## Audio coverage (actual)

| Role | Human | Synthetic |
| --- | ---: | ---: |
| Word | 1,370 (Lingopolo) | 130 (Edge TTS Premwadee; Niwat for ผม and ครับ) |
| Sentence | 998 (Lingopolo 966, Tatoeba 32) | 502 (Niwat for male-speaker sentences, Premwadee otherwise) |

Three Wikimedia Commons word recordings were found but not used, because their uploader does not declare Thai as a native language on Commons (README §7).

## Card images

| Front | Romanisation open | Answer |
| --- | --- | --- |
| ![Front](images/front-mobile.png) | ![Romanisation](images/front-romanisation-mobile.png) | ![Answer](images/answer-mobile.png) |

| Irregular spelling (expanded) | Dark mode | Long word at 320 px |
| --- | --- | --- |
| ![Read as](images/read-as-mobile.png) | ![Dark](images/answer-dark-mobile.png) | ![320 px](images/long-word-320.png) |

Also: [desktop answer](images/answer-desktop.png) and the [backend-rendered native Anki HTML](images/native-anki-render.png). The images come from the real templates rendered in Chromium with browser audio controls; in Anki the `[sound:]` tags appear as replay buttons. They are not screenshots of the Anki application window.

## Remaining human and device review

- **Native-speaker review is pending.** No native speaker has yet proofread the 502 authored sentences and the translations, or listened to every clip. Every manifest entry has `review_status: pending native review`.
- **AnkiDroid and AnkiMobile have not been tested on devices.** Chromium at phone widths and the desktop backend are layout evidence only. The romanisation toggle uses a plain `<details>` element, which works without JavaScript; the optional "remember" script uses `localStorage`, which some clients may not keep between cards.
- Synthetic speech can mispronounce: Edge TTS reads the exact Thai text, but tone or vowel-length slips are possible. The cards label it as synthetic.
- Lingopolo does not name its speakers and some of its glosses describe another sense of the same word; recordings were matched by exact Thai text, not by English gloss.
- Frequency rankings depend on word segmentation; teaching order is curated. No learner trial has measured retention or review time.
