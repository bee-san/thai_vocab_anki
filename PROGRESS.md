# Progress

Task: build "Thai From Zero · 1.5K", a 1,500-note beginner Thai vocabulary Anki deck, modelled on the owner's Spanish spec (bee-san/spanish_anki) and linked to the alphabet deck (bee-san/thai_anki). Shared rules: `/home/skerraut/herd-hachidori/i421/prompts/_anki-rules.md`.

## Phases

| Phase | Status |
| --- | --- |
| 0. Create private repo, seed PROGRESS.md | done 2026-10-02 |
| 1. Research + audio feasibility tests | done 2026-10-02 |
| 2. README.md spec, commit + push | done 2026-10-02 |
| 3. Data pipeline: frequency ranking, dictionary extraction, 1,500-word selection | in progress (candidates.tsv done) |
| 4. Author meanings/examples/notes (i+1) | pending |
| 5. Pronunciation data (Paiboon, RTGS, IPA, tone/class) | pending |
| 6. Audio: human where available, Edge TTS th-TH for gaps | pending |
| 7. genanki builder, templates, preset, pilot + full apkg, previews, guides | pending |
| 8. Validation + 50-note spot-check | pending |
| 9. Docs (SOURCES.md, licenses/, WORDS.md), push | pending |
| 10. Release v1.0.0 with .apkg | pending |

## Environment

- `uv sync --python 3.12 --extra test` creates `.venv` (genanki 0.13.1, edge-tts 7.2.8, pythainlp 5.3.8, playwright 1.63.0).
- ffmpeg/ffprobe 7.0.2 static build installed in `~/.local/bin` (johnvansickle.com, md5 verified).
- `anki==26.9.3` wheels need glibc ≥ 2.35; host has 2.34, so native Anki validation runs in Docker (`python:3.12-slim-bookworm`, glibc 2.36).
- Chromium for Playwright: `~/.cache/puppeteer/chrome/linux-153.0.8010.36/chrome-linux64/chrome`.

## Decisions

- Repo created private on 2026-10-02; empty repo, so work is pushed directly to `main` (allowed by the shared rules for brand-new empty repos).
- Frequency: 0.40 subtitles (re-segmented) + 0.35 TTC textbook + 0.25 TNC written, log fpm. wordfreq has no Thai; Phupha too noisy.
- Pronunciation source of truth: Wiktionary (kaikki dump 2026-09-28) Paiboon / Royal Institute / IPA / phonemic respelling.
- Audio: Lingopolo exact-text (CC BY-NC-SA 4.0) → Lingua Libre/Commons → Edge TTS Premwadee (female) / Niwat (male sentences). Achara is not served by Edge.
- Examples stored pre-segmented with `|`; vocabulary check is exact against teaching order.
- IDs: must not reuse alphabet deck 1930710621–1930710623.

## Next

- Select and order 1,500 entries; then author entries in batches.
