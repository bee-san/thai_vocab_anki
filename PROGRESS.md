# Progress

Task: build "Thai From Zero · 1.5K", a 1,500-note beginner Thai vocabulary Anki deck, modelled on the owner's Spanish spec (bee-san/spanish_anki) and linked to the alphabet deck (bee-san/thai_anki). Shared rules: `/home/skerraut/herd-hachidori/i421/prompts/_anki-rules.md`.

## Phases

| Phase | Status |
| --- | --- |
| 0. Create private repo, seed PROGRESS.md | done 2026-10-02 |
| 1. Research + audio feasibility tests | done 2026-10-02 |
| 2. README.md spec, commit + push | done 2026-10-02 (7248f93) |
| 3. Data pipeline: frequency ranking, dictionary extraction, 1,500-word selection | done (data/candidates.tsv, data/wordlist.txt) |
| 4. Author meanings/examples/notes (i+1) | done: 1,500 examples, 100% only-target after card 100; 998 swapped to native-recorded sentences |
| 5. Pronunciation data (Paiboon, RTGS, IPA, tone/class) | done: 2,378 syllables, all explained by the rules (written or respelled) |
| 6. Audio: human where available, Edge TTS th-TH for gaps | done: words 1,370 human / 130 synthetic; sentences 998 human / 502 synthetic |
| 7. genanki builder, templates, preset, pilot + full apkg, previews, guides | done (deck.py, th15k/templates.py, scripts/make_docs.py) |
| 8. Validation + 50-note spot-check | done: validate.py 38/38, native Anki 26.9.3, browser checks, pytest 46, spot-check + independent audit (docs/SPOT_CHECK.md) |
| 9. Docs (SOURCES.md, licenses/, WORDS.md, DESIGN, VALIDATION), push | done |
| 10. Release v1.0.0 with .apkg | done 2026-10-02: https://github.com/bee-san/thai_vocab_anki/releases/tag/v1.0.0 (tag on b2647cd; assets re-downloaded and verified against SHA256SUMS) |

## Release v1.0.0 assets

| Asset | Bytes | SHA-256 |
| --- | ---: | --- |
| Thai_From_Zero_1.5K.apkg | 38,991,193 | d328c0c9312786b5f5aa6cadd1ba7d89808707cc0862dabb34173f5b889d8b49 |
| Thai_From_Zero_1.5K_Pilot.apkg | 1,356,244 | eae0de36dfc0f2a3e170693d902a9c609905aa3813d85740e3b0800efb9d1b07 |
| Thai_From_Zero_1.5K_Guide_and_Preview.zip | 33,468,702 | 13592b839b1646d60a22921716745d41c38f90a4af986bbb5ae57cd0577b5145 |

## Environment

- `uv sync --python 3.12 --extra test` creates `.venv` (genanki 0.13.1, edge-tts 7.2.8, pythainlp 5.3.8, playwright 1.63.0, pytest 9.1.1).
- ffmpeg/ffprobe 7.0.2 static build in `~/.local/bin` (johnvansickle.com, md5 verified).
- `anki==26.9.3` wheels need glibc ≥ 2.35 (host 2.34), so `scripts/validate_anki.sh` runs it in Docker `python:3.12-slim-bookworm`.
- Chromium: `~/.cache/puppeteer/chrome/linux-153.0.8010.36/chrome-linux64/chrome` (override with `CHROMIUM_PATH`).
- Caches (gitignored): `.cache/sources` (kaikki dump, Tatoeba exports), `.cache/lingopolo` (listing pages), `.cache/audio` (raw downloads, TTS). `media/*.mp3` is generated and gitignored; `data/media-manifest.json` is committed.

## Decisions

- Repo was brand new and empty, so work went straight to `main` (allowed by the shared rules).
- Frequency: 0.40 subtitles (re-segmented with newmm) + 0.35 TTC + 0.25 TNC, log fpm. wordfreq has no Thai; Phupha too noisy.
- Pronunciation source of truth: Wiktionary (kaikki dump 2026-09-28). Tones are explained from the written syllable when the rules reproduce Wiktionary's sounds and tone, otherwise from Wiktionary's respelling, shown as "Read as" (160 words).
- Homographs as separate senses: ผม#hair, ที่#which, คืน#return, ใต้#south, ถูก#passive.
- Audio: exact-text Lingopolo (CC BY-NC-SA 4.0) → native-speaker Commons/Lingua Libre (Babel th / th-N required; none qualified) → Edge TTS Premwadee (female) / Niwat (male sentences, ผม, ครับ). Achara is not served by Edge.
- Native-recorded sentences preferred wherever a Lingopolo/Tatoeba sentence already satisfies the vocabulary rule (scripts/find_human_sentences.py; reviewers swapped 998).
- IDs: deck 1938215001, model 1938215002, preset 1938215003 (alphabet deck uses 1930710621–1930710623). GUIDs = genanki.guid_for('thai-from-zero-1500-v1', entry ID).
- Because of CC BY-NC-SA material, the deck is for personal non-commercial use (SOURCES.md).

## Remaining (not blocking v1.0.0)

- Native-speaker proofreading of authored sentences/translations and listening review of all clips (manifest `review_status: pending native review`).
- AnkiDroid / AnkiMobile testing on real devices.

## Rebuild

See README "Build and validate". Release assets come from `scripts/make_release.py` (build/release/ with SHA256SUMS).
