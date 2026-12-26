# Thai From Zero · 1.5K

[![Discord](https://img.shields.io/discord/754001738184392704?logo=discord&label=Discord)](https://characterdictionary.tokyo/discord)

## Project status

**Built and released as v1.0.0.** The plan below has been implemented: 1,500 notes, word and sentence audio for every note, light and dark templates, a three-a-day preset, a 30-card pilot, and automated, native-Anki and browser validation. Native-speaker proofreading and phone-app testing are still pending (see [docs/VALIDATION.md](docs/VALIDATION.md)). Progress and decisions are logged in [PROGRESS.md](PROGRESS.md).

### Start studying

1. Download `Thai_From_Zero_1.5K.apkg` from the [v1.0.0 release](https://github.com/bee-san/thai_vocab_anki/releases/tag/v1.0.0) and import it into Anki (or start with `Thai_From_Zero_1.5K_Pilot.apkg`, the first 30 cards; importing the full deck later keeps their reviews).
2. Keep "Import deck presets" on. Check the deck options: **3 new cards/day**, **9999 reviews/day**, **Ascending position**, **Order gathered**, **show new cards after reviews**.
3. Open `Start_Here.html` from the release's guide zip for the first session, grading, the romanisation toggle, and a tones refresher.
4. On each card, read the word and its sentence, decide what the word means, reveal, listen to the word and the sentence, and say both once. Again if you missed the meaning, Good if you knew it.

| What you get | Actual v1.0.0 |
| --- | --- |
| Notes / cards | 1,500 / 1,500, in teaching order (pilot: 30) |
| Examples using only earlier words (after card 100) | 1,400 of 1,400 (100%) |
| Word audio | 1,370 human (Lingopolo), 130 synthetic (Edge TTS, Thai voices) |
| Sentence audio | 998 human (Lingopolo 966, Tatoeba 32), 502 synthetic |
| Words with a "read as" respelling | 160 |

Browse: [all 1,500 words](docs/WORDS.md) · [design decisions](docs/DESIGN.md) · [validation evidence](docs/VALIDATION.md) · [50-note spot-check](docs/SPOT_CHECK.md) · [sources and licences](SOURCES.md) · [authoring rules](docs/AUTHORING.md) · [media manifest](data/media-manifest.json)

![Answer side at phone width](docs/images/answer-mobile.png)

### Build and validate

Requires Python 3.12 with [uv](https://docs.astral.sh/uv/), ffmpeg/ffprobe, Docker (for Anki's backend, whose wheel needs glibc ≥ 2.35) and a Chromium binary (`CHROMIUM_PATH`).

```sh
uv sync --python 3.12 --extra test
.venv/bin/python scripts/fetch_sources.py        # frequency lists, Wiktionary, Tatoeba (cached in .cache/)
.venv/bin/python scripts/lingopolo_index.py      # one-time polite crawl of Lingopolo's dictionary listing
.venv/bin/python scripts/build_candidates.py     # data/candidates.tsv
.venv/bin/python scripts/extract_wiktionary.py   # data/sources/wiktionary-deck.json
.venv/bin/python scripts/check_entries.py        # vocabulary rule for data/examples/*.txt
.venv/bin/python scripts/fetch_audio.py          # human audio first, Edge TTS for gaps (cached)
.venv/bin/python deck.py                         # build/*.apkg, build/notes.json
.venv/bin/python scripts/make_docs.py            # previews, Start Here, docs/WORDS.md
.venv/bin/pytest -q
.venv/bin/python scripts/validate.py             # content, pronunciation, audio, packages
scripts/validate_anki.sh                         # native Anki 26.9.3 in a disposable container
.venv/bin/python scripts/validate_visuals.py     # layouts, contrast, playback, screenshots
.venv/bin/python scripts/make_release.py         # build/release/ with SHA256SUMS
```

The editable sources are `data/wordlist.txt` (one line per entry, in teaching order) and `data/examples/*.txt` (one segmented example per entry); see [docs/AUTHORING.md](docs/AUTHORING.md). Generated audio lives in `media/` (gitignored); its provenance and checksums are in `data/media-manifest.json`.

The sections below are the implementation plan the build follows.

The deck is inspired by [Kaishi 1.5k](https://github.com/donkuri/kaishi) and follows the owner's [Spanish From Zero · 1.5K](https://github.com/bee-san/spanish_anki) plan. Its Thai curriculum, examples, and design are selected independently. It is not an official Kaishi adaptation or an affiliated release.

It is the second step after the owner's alphabet and reading deck, [Thai From Zero](https://github.com/bee-san/thai_anki). **Do that deck first.** This deck assumes the learner can sound out simple Thai syllables and knows what consonant class, live/dead syllables, and tone marks are. It reuses that deck's conventions (Standard Central Thai, Noto Thai Looped font, cream/teal design, three new cards a day, native audio first) but has its own note type, deck, and preset identities.

## 1. Learner, purpose, and agreed choices

| Item | Decision |
| --- | --- |
| Starting level | Complete beginner in vocabulary who has finished, or nearly finished, the Thai From Zero reading deck |
| Explanation language | English |
| Thai variety | Standard Central Thai (Bangkok) pronunciation and everyday vocabulary |
| Main purpose | Understand written and spoken everyday Thai |
| Size | Exactly 1,500 vocabulary entries, with one recognition card per entry |
| Script | Thai script first. Every card shows the Thai spelling with its tone marks, per-syllable tone, and consonant-class information |
| Romanisation | Optional toggle: Paiboon-style (tones and vowel length marked) plus RTGS (the official system used on signs). Hidden until tapped |
| Audio | Free human recordings where suitable; clearly labelled Thai synthetic speech (Edge TTS `th-TH`) for gaps |
| Daily starting pace | Three new cards per day, reviews first |
| Design | Calm, readable, phone friendly, with dark mode; visually related to the alphabet deck |
| Distribution | Personal Anki package attached to a GitHub release of this private repository |

The intended outcome is a vocabulary foundation for beginner reading, listening, and later sentence mining. The deck should make early study approachable and its examples increasingly understandable. It does not promise fluency or a particular examination level.

At three new entries per study day, introducing the full deck takes approximately **500 study days**. This is an introduction schedule, not a mastery estimate or a promise that reviews always fit in five to ten minutes. The guide explains how to raise the pace or pause new cards when reviews become too demanding.

## 2. Research and market comparison

Research was checked on **2 October 2026**. These findings guide the design; they do not establish that another deck's complete contents have been audited.

| Resource | Relevant findings | Application to this project |
| --- | --- | --- |
| [Kaishi 1.5k](https://github.com/donkuri/kaishi) | Japanese beginner deck: large target word with the word highlighted in its sentence on the front; reading, meaning, sentence translation, separate word and sentence audio, and notes on the back; modular fields; silence-trimmed, loudness-normalised audio; about 120 of 1,500 sentences needed fixing after selection | Adopt the focused recognition task, modular fields, highlighted context, and audio processing. Thai readings are a toggle rather than always-on furigana |
| [Spanish From Zero · 1.5K](https://github.com/bee-san/spanish_anki) (owner's plan) | 1,500 curated, frequency-informed notes; at least 90% of post-introduction examples introduce only the target; human audio first, labelled synthetic gaps; three a day; disposable-profile Anki validation | The template for this plan. Thai replaces articles/gender with classifiers, tones, and consonant class |
| [Thai From Zero](https://github.com/bee-san/thai_anki) (owner's alphabet deck) | 321 cards, 191 native Lingopolo recordings, tone/class rule cards, looped and modern fonts, no card JavaScript, verified pilot→full upgrade | Prerequisite. Reuse its audio source, rule vocabulary (class, live/dead, marks), fonts, palette, and validation approach |
| [Thai 1000 Common Words (incl. Audio, Phonetics, Examples)](https://ankiweb.net/shared/info/588542997) | L-Lingo app word bank: 1,000 notes, 999 audio files, classifiers, phonetics, an example per word; updated 2017. Its example sentences are pre-split with spaces and fairly long (e.g. a 15-word sentence for หมวก “hat”); a reviewer calls it “not the best for a beginner” | Classifiers and examples are valued; keep beginner sentences short and built from known words. Its content is promotional app material, not reused |
| [1000 Most Common Thai Words v2](https://ankiweb.net/shared/info/416262160) | Ordered by a Chulalongkorn frequency list; Google TTS audio; 2,000 cards (both directions); several meanings per card; many notes have no example. A review says the multiple definitions are “terrible for beginners” | One primary sense per card, recognition only, every entry with an example, synthetic audio labelled. Pure corpus order is not a beginner order |
| [Pocket Thai Vocabulary](https://ankiweb.net/shared/info/293019843) | 514 audio files; the author retains all rights and asks that audio not be reused | Not a source |
| [Thai for Beginners](https://ankiweb.net/shared/info/34583869) | 644 notes from Benjawan Poomsan Becker's textbook vocabulary; English→Thai; alphabetical order | Textbook coverage is useful as a sanity check of beginner topics; copyrighted content is not reused |
| [Thai Language: Beginner – Advanced](https://ankiweb.net/shared/info/368253253) | 1,469 mixed words, phrases, and colloquial expressions; 2012; a reviewer reports broken audio | Colloquial register matters; a curated progression with working, offline media is the gap |
| [ThaiPod101 core words](https://www.thaipod101.com/thai-core-words/) | Core 100 is public with word and sentence audio; the Core 2000 list is a premium feature | Quality benchmark for word + sentence audio. Its terms do not allow redistribution, so it is not a source |
| [Lingopolo Thai](https://lingopolo.org/thai/dictionary) | Free; CC BY-NC-SA 4.0; a public dictionary listing of words *and* example sentences, each with a native recording; no frequency order or spaced-repetition deck | Primary human audio source for words and, where an exact sentence fits, sentences |
| [Flashcardo / Pinhok 1000 Thai flashcards](https://flashcardo.com/thai-flashcards/) | 1,000 frequency-dictionary words, single translations | Another frequency-first word list; no reusable licence, not a source |

The gap this deck fills: a free, Kaishi-style, frequency-informed but beginner-ordered Thai deck whose examples are built from already-introduced words, with human audio where it exists, offline media, Thai-script-first cards, and explicit tone/class information that continues the alphabet deck.

### Frequency and word-list evidence

| Source | What it is | Licence | Role |
| --- | --- | --- | --- |
| [Thai National Corpus](https://www.arts.chula.ac.th/ling/tnc/) word counts (`tnc_freq.txt` in [PyThaiNLP 5.3.8](https://github.com/PyThaiNLP/pythainlp/blob/v5.3.8/pythainlp/corpus/corpus_license.md)) | 106,122 word types from a written corpus of standard Thai | CC0 1.0 | Written-register frequency (weight 0.25) |
| Thai Textbook Corpus (`ttc_freq.txt`, PyThaiNLP) | 19,493 word types from school textbooks | CC0 1.0 | Educational/beginner frequency (weight 0.35) |
| [FrequencyWords](https://github.com/hermitdave/FrequencyWords) OpenSubtitles 2018 `th_50k` | 50,000 subtitle “words”. Many are unsegmented phrases (ฉันรู้, เกิดอะไรขึ้น), English, or mis-decoded text (เธ…) | Content CC BY-SA 4.0 | Spoken-register frequency (weight 0.40) after re-segmenting each phrase with PyThaiNLP `newmm`, crediting its count to every dictionary word it contains, and dropping mojibake and mostly-unknown phrases (4,408 dictionary words recovered) |
| [Wiktionary: top 2000 Thai words from Chula University](https://en.wiktionary.org/wiki/Wiktionary:Frequency_lists/Thai_Chula) | Archived Chulalongkorn top-2000 list | CC BY-SA 4.0 | Cross-check; 1,987 entries resolve to Wiktionary headwords |
| [Wiktionary: 200 basic Thai words](https://en.wiktionary.org/wiki/Appendix:200_basic_Thai_words) | Basic-vocabulary appendix | CC BY-SA 4.0 | Coverage check for core beginner vocabulary |
| [wordfreq](https://pypi.org/project/wordfreq/) | Multi-source frequencies | — | Considered; **Thai is not a supported language** |
| PyThaiNLP Phupha (Common Crawl) | 62,264 types | — | Considered; its top entries are single letters and fragments (น, ร, อ, “word”), so it is not used |
| [Leipzig Corpora Collection](https://wortschatz.uni-leipzig.de/en/download/) | News/web word lists | CC BY 4.0 | Considered; overlaps the written TNC signal, not needed |

Combined score: `0.40·log10(1+fpm_subtitles) + 0.35·log10(1+fpm_textbook) + 0.25·log10(1+fpm_written)` (fpm = occurrences per million in that source). Spoken and textbook frequency are weighted above written news-heavy frequency because the learner is a beginner aiming at everyday comprehension. The candidate table is `data/candidates.tsv`; its first rows are ไม่, ไป, ได้, ที่, จะ, เป็น, ว่า, แล้ว, มา, ก็.

Thai has no spaces between words, so every count depends on a segmenter. Counts are evidence for selection, not ground truth. Frequency informs selection; teaching order also depends on usefulness, example dependencies, and beginner difficulty. The finished deck describes itself as **curated and frequency informed**, not as the exact 1,500 most frequent Thai words.

### Dictionary and pronunciation evidence

- [Wiktionary](https://en.wiktionary.org/) via the [kaikki.org Thai extract](https://kaikki.org/dictionary/Thai/) (dump of 28 September 2026; CC BY-SA 4.0 and GFDL): 21,020 entries for 17,629 headwords. 17,480 headwords have Paiboon, Royal Institute (RTGS), and IPA; 1,640 noun entries give classifiers; 176 headwords link a Commons recording. It covers 962 of the TNC top 1,000.
- Wiktionary's phonemic respellings mark clusters and leading ห explicitly (คฺรับ, หฺนัง-สือ, สะ-หฺวัด-ดี) and its IPA gives one tone per syllable (`/kʰɔːp̚˨˩.kʰun˧/`). These are the pronunciation source of truth.
- [PyThaiNLP](https://github.com/PyThaiNLP/pythainlp) syllable splitting (`dict` engine), `tone_detector`, and `sound_syllable` apply spelling rules independently. They agree with Wiktionary on ordinary words (ขอบ low/dead, คุณ mid/live, ผู้ falling, หญิง rising) and disagree on irregular spellings, which is exactly where a note is needed.

### Audio evidence and practical access

Every source below was actually requested from this build machine on 2 October 2026; downloaded samples were probed and fully decoded with ffmpeg 7.0.2.

| Source | What was tested | Result | Licence | Role |
| --- | --- | --- | --- | --- |
| [Lingopolo](https://lingopolo.org/thai/dictionary/thai-english/a) | All 507 Thai–English dictionary listing pages (one connection, 1.2 s apart, no search pages, which robots.txt disallows); word กิน (“to eat”) and sentence ฉันอยากกิน (“I want to eat”) | 16,432 entries / 15,856 distinct Thai texts, each with exact Thai text, English, entry URL, and an MP3 (`data/sources/lingopolo-index.json`). About 8,200 are sentences. **Exact headword recordings exist for 100 of the top 100, 880 of the top 1,000, and 1,230 of the top 1,500 candidates.** Samples: 0.86 s and 1.25 s MP3s, decode cleanly. None of the 360 cached listing pages labels a recording as synthetic; speakers are not named, and the site says unattributed recordings were most probably made by Lingopolo | [CC BY-NC-SA 4.0](https://lingopolo.org/copyright-information) | Primary human word audio; human sentence audio when the exact sentence is used |
| [Tatoeba](https://tatoeba.org/en/downloads) | Weekly exports; audio download for #499081 ขอบคุณ | 6,851 Thai sentences, 4,817 with English translations, 721 with audio. 588 recordings are CC BY 4.0 (ThaiVoice 390, TonySpeaks 198); 133 carry no licence and are excluded. Sample 1.15 s MP3 decodes cleanly | Text CC BY 2.0 FR; audio CC BY 4.0 | Candidate example sentences with human audio |
| [Lingua Libre](https://commons.wikimedia.org/wiki/Category:Lingua_Libre_pronunciation-tha) | Commons category API; กฎ WAV | 289 recordings by 4 speakers; covers 41 of the TNC top 1,000. Sample 0.71 s WAV decodes | Per file (CC BY-SA 4.0 normally) | Word-audio fallback, native speakers only |
| [Commons Thai pronunciation](https://commons.wikimedia.org/wiki/Category:Thai_pronunciation) | Category API; Th-Thai.ogg | 246 files; 176 Wiktionary headwords link one. Sample 0.79 s OGG decodes | Per file | Word-audio fallback |
| [edge-tts](https://github.com/rany2/edge-tts) 7.2.8 (Microsoft Edge online TTS) | Voice list; กิน and ผมอยากกินข้าวครับ with each Thai voice | `th-TH-PremwadeeNeural` (female) and `th-TH-NiwatNeural` (male) are offered and produce 24 kHz mono 48 kbps MP3 (1.87 s word, 2.1–2.2 s sentence, including padding) that decodes cleanly. `th-TH-AcharaNeural`, listed for Azure, returns no audio from this service | Microsoft service terms; personal study use; labelled synthetic | Gaps: words without a human clip and authored sentences |
| ThaiPod101 | Core 100 page (HTTP 200) | Public word and sentence audio | Proprietary terms | Not used |
| Forvo | Direct requests (HTTP 403 in the alphabet project); API needs credentials | Not usable | Proprietary | Not used |

**Feasibility conclusion:** human word recordings are available for roughly 80–90% of the likely vocabulary through Lingopolo's listing (with Lingua Libre/Commons as a small fallback), and about 8,800 human sentence recordings exist (Lingopolo ≈8,200, Tatoeba 588 licensed) for sentences that happen to fit; Edge TTS reliably fills every gap with a Thai voice of the right gender. The build cannot honestly be advertised as fully native-recorded. Sentence audio will be mostly synthetic because examples are written to the curriculum constraint; actual human/synthetic counts are reported separately for words and sentences.

**Actual result (v1.0.0):** 1,370 of 1,500 word clips are human (Lingopolo). Sentence audio turned out better than expected: a finder listed recorded Lingopolo and Tatoeba sentences that already satisfy the vocabulary rule for an entry, and reviewers adopted them where they were at least as good, so 998 of 1,500 examples have a native recording (502 synthetic). No Commons recording qualified under the native-speaker rule.

## 3. Vocabulary selection

The full package must contain **exactly 1,500 complete vocabulary notes and 1,500 cards**.

### Candidate selection

1. Rank candidates with the combined score above, restricted to Wiktionary headwords that have an English gloss and a pronunciation (`scripts/build_candidates.py` → `data/candidates.tsv`).
2. Thai has no inflection, so there are no plural or conjugated duplicates. The grouping problem is **segmentation and compounds**: keep lexicalised compounds whose meaning is not obvious from their parts (โรงเรียน “school”, ห้องน้ำ “bathroom”, เข้าใจ “understand”, ขอบคุณ “thank you”) as their own entries; do not add transparent phrases (กินข้าว, ไปทำงาน) as entries.
3. Prioritise everyday comprehension: pronouns and politeness, common verbs, function words and particles, question words, numbers and classifiers, people and family, food, home, time, places, movement, shopping, feelings, and recurring vocabulary of ordinary conversation and stories.
4. Remove proper names (except ไทย and a few place words learners need), affix-only entries, archaic or royal register (ทรง, พระองค์), transcription noise, obscure technical terms, vulgar words, and redundant variants. Keep transparent loanwords (โทรศัพท์, คอมพิวเตอร์, กาแฟ) when they are genuinely common.
5. Select one primary sense and example for each entry. Put useful alternate senses, colloquial pronunciations, and register notes in answer-side notes rather than requiring recall of a whole dictionary entry.
6. Record exclusions and manual inclusions with reasons, and keep corpus rank separate from teaching position.

Grammatical words (จะ, แล้ว, กำลัง, ก็, ที่, ว่า, การ/ความ) are entries: they are among the most frequent words and beginners need to recognise them in every sentence. Their cards teach the common function with a short example rather than a translation that does not exist in English.

### Curriculum progression

| Positions | Teaching emphasis |
| --- | --- |
| 1–100 | An approachable introduction: greetings and polite particles, I/you/he, yes/no and questions, the most common verbs, numbers 1–10, everyday food, people, and places, with very short examples |
| 101–500 | Everyday comprehension: home, food, time, movement, work, shopping, requests, descriptions, classifiers, and connected sentences |
| 501–1,500 | Broader recognition: feelings, relationships, explanations, common events, and vocabulary useful in ordinary stories and media |

These are teaching stages, not examination-level claims. Mix topics and separate easily confused words (ซ้าย/ขวา, ใกล้/ไกล, ขาย/ซื้อ, ข่าว/ข้าว) where practical. Tags group topics for browsing; the study queue follows the cumulative teaching order.

### Example sentence rules

- Each entry has one natural Thai example and an English translation that keeps its intended meaning.
- Examples are stored **pre-segmented** (`ผม|อยาก|กิน|ข้าว|ครับ`). Thai has no word spaces; explicit segmentation makes the vocabulary check exact and gives the card a word-by-word breakdown. The joined tokens must equal the displayed sentence.
- The target appears as its own token and is highlighted. Thai does not inflect, so the displayed form is the headword (reduplication with ๆ is recorded explicitly).
- Use particularly short examples in the first 100 entries. A brief natural expression is acceptable while the learner is building the first sentence ingredients; any not-yet-introduced word is glossed on the answer.
- After the introduction, at least **90% of examples introduce only the target** (target + previously introduced words + the small allowlist). The rate is measured against teaching order, not learner mastery. Exceptions are glossed on the answer and listed in the validation report.
- Allowlist: Arabic numerals, a short list of glossed personal names (สมชาย, มานี …), and punctuation. Nothing else is “free”: polite particles and pronouns are early entries.
- A run of adjacent tokens that spells a later deck headword (โรง|เรียน before โรงเรียน is introduced) fails validation, so segmentation cannot hide a new word.
- Speaker consistency: ผม…ครับ examples imply a male speaker and ฉัน…ค่ะ/คะ a female speaker; synthetic audio uses a voice of the matching gender.
- Prefer common, reusable constructions. Do not force unnatural Thai merely to pass a difficulty check. Lingopolo or Tatoeba sentences with human recordings are preferred whenever one fits the sense and the constraint.

## 4. Thai-specific learning support

Answer-side help is short and immediately useful:

- **Tones per syllable**, from Wiktionary IPA, shown as text (never colour alone) with a small pitch-contour icon.
- **Spelling → tone**: for each syllable, the initial consonant's class, live/dead, and tone mark that produce the tone, in the alphabet deck's terms (“ข high class + dead syllable + no mark → low”). Where the spelling is irregular (ทราบ is said ซาบ, จริง is said จิง, ก็ is said gɔ̂) the note says so instead of applying a rule that does not fit.
- **Classifiers** for countable nouns (หนังสือ → เล่ม, หมา → ตัว), cross-checked with Wiktionary. Classifiers are also entries in their own right.
- **Register and speaker**: ครับ/ค่ะ/คะ, ผม/ฉัน/ดิฉัน, formal versus colloquial words (รับประทาน/ทาน/กิน), and colloquial pronunciations (เขา kǎo → káo, ฉัน chǎn → chán, ไหม mǎi → mái).
- **Compounds**: show the parts of a compound when they are already known (โรง + เรียน), so new words connect to old ones.
- **Word by word**: an optional breakdown of the example, token by token, with each token's meaning in that sentence.
- **Modern font**: the target is repeated in a loopless modern Thai font, because signs and apps rarely use looped type.

The core review task remains understanding the target in context. Tones, classifiers, and alternate senses are not additional mandatory answers on the same card.

## 5. Orthography and romanisation

- Thai spelling is shown exactly as written, including tone marks, ๆ, and ์. The primary font is Noto Sans Thai Looped (as in the alphabet deck), with Noto Sans Thai for the modern-font line and Noto Sans for Latin text, IPA, and romanisation diacritics. Fonts are bundled for offline study.
- **Paiboon-style romanisation** (Wiktionary's Paiboon+ data): tones as diacritics (à low, â falling, á high, ǎ rising, unmarked mid), vowel length by doubling (aa, ii), and distinct vowels ɛ ɔ ʉ ə; unaspirated stops as bp/dt and aspirated as p/t/k. It is the sound aid.
- **RTGS** (Royal Thai General System, Wiktionary “Royal Institute” data): the official system on road signs and maps. It marks neither tone nor vowel length, so it is shown second and labelled as such.
- **IPA** is available in collapsed detail for learners who want it.
- Romanisation is a **toggle**: a tap-to-reveal control on front and back, hidden by default. It works without JavaScript; where the client allows it, a tiny script remembers the last choice so it stays open or closed across cards. A documented one-line Styling change shows it permanently.
- Example-sentence romanisation is assembled from each token's Wiktionary Paiboon form, so it is consistent with the word cards. Where a word has dictionary and colloquial pronunciations, the dictionary form is shown and the colloquial form is noted.

## 6. Card experience and visual design

### Front

1. A large, prominent Thai target.
2. A short Thai example with the target highlighted (bold and underlined, not colour alone).
3. One simple prompt: **“What does this mean here?”**
4. A collapsed **Romanisation** toggle.

English meanings, translations, and audio stay on the answer. Default recognition cards play audio after the learner attempts the answer.

### Answer

1. The primary English meaning, positioned for quick feedback (Anki's answer scroll anchor).
2. Part of speech and, for nouns, the classifier.
3. Separate, labelled replay controls for word and sentence audio, each with a small **human** or **synthetic** label and source.
4. Per-syllable tone chips (Thai syllable, tone name, consonant class).
5. The Thai example and its English translation; optional word-by-word breakdown.
6. One concise usage note; longer reference information (spelling → tone, IPA, modern font, other senses) collapsed.

Autoplay word audio followed by sentence audio through normal Anki audio fields. Replay controls remain available independently.

### Visual specification

- Warm cream background, dark ink text, and restrained teal and saffron accents, related to the alphabet deck.
- Large target text with generous Thai line height so stacked vowels and tone marks never clip.
- Dark mode with separately checked foreground, background, and highlight colours (WCAG AA contrast, tested automatically).
- Text labels for tones, classes, and audio type; nothing depends on colour alone.
- Comfortable phone layouts at 320 px and up, including long words, long sentences, and expanded details.
- Bundled fonts and media for offline study; standard Anki audio controls; essential experience usable without card JavaScript.

Images are not part of this deck. Most frequent Thai words are abstract or grammatical, and inaccurate pictures were Kaishi's most criticised feature.

### Review instructions

Attempt to understand the target before revealing the answer. Use **Again** when the meaning was missed and **Good** when it was recalled. Synonymous English wording is acceptable. Listen, then imitate once; exact translation of the whole sentence is not the pass/fail task. Try reading the Thai before opening the romanisation.

## 7. Audio sourcing and processing

Every entry requires both **word audio and example audio**: 3,000 audio references, not necessarily 3,000 distinct files.

### Source policy

1. **Words**: an exact-spelling Lingopolo recording of the bare headword; else a native-speaker Lingua Libre or Commons recording of the exact spelling; else `th-TH-PremwadeeNeural`.
2. **Sentences**: if the example is an exact Lingopolo or CC BY 4.0 Tatoeba sentence, use its recording. Otherwise synthesise the exact text: `th-TH-NiwatNeural` for male-speaker sentences (ผม, ครับ), `th-TH-PremwadeeNeural` otherwise.
3. Exact text matching is mandatory (after normalising whitespace and final punctuation). A Lingopolo entry whose Thai includes extra words, a gender note, or a different spelling is not a match.
4. Never use a voice of another language. If a Thai voice becomes unavailable, use the other Thai voice and record the substitution.

Synthetic speech is labelled as synthetic on the card and in the manifest. The documentation reports actual human and synthetic counts separately for words and examples.

### Media pipeline

- Cache successful downloads and syntheses so interrupted builds resume. Limit concurrency (Lingopolo: one connection with a delay; Edge TTS: two at a time), use bounded retries, and write a missing-media report.
- Deterministic filenames from the source URL or spoken text + voice hash, prefixed `th15k_` to avoid collisions with the alphabet deck's `thai_` files.
- Keep originals. Convert OGG/WAV to MP3 for client compatibility; trim leading/trailing silence and normalise loudness conservatively (no clipping, no cutting speech).
- Validate file type, duration, checksum, and full decoding with ffprobe/ffmpeg. Reject empty, truncated, or error-page responses.

Each manifest entry records its card association, role (word/sentence), human/synthetic type, spoken text, provider, source URL or sentence/recording ID, speaker or voice, licence and attribution, local filename, checksum, duration, retrieval date, and review status.

## 8. Data, build, and Anki compatibility

### Canonical vocabulary data

One editable source of truth, in teaching order: `data/wordlist.txt` (one line per entry: headword with optional sense suffix, part of speech, meaning, short gloss, classifier, note, topic tags) and `data/examples/*.txt` (one line per entry: segmented example, translation, sentence note, glossed extras). Together they cover, per entry:

- Stable identifier (independent of position), teaching position, Thai headword, part of speech, primary meaning, other senses, classifier.
- Segmented example, English translation, optional per-token glosses, example source (authored / Lingopolo / Tatoeba), usage note, topic tags.
- Frequency evidence and candidate rank (joined from `data/candidates.tsv`).

Pronunciation (Paiboon, RTGS, IPA, syllables, tones, class analysis) is derived from Wiktionary data plus the spelling-rule engine, with explicit overrides recorded in `data/pronunciation-overrides.yaml`. Generated word lists, previews, and reports all come from the same data. Unicode is preserved exactly; lexical identity is separate from spelling edits and teaching position.

### Package builder

- Adapt the alphabet project's package, guide, preview, and validation workflow; build with `genanki==0.13.1` (pinned with `uv`).
- A dedicated note type, **Thai From Zero 1.5K · Vocabulary**, with separate fields (Thai, Meaning, POS, Classifier, Paiboon, RTGS, IPA, Syllables, Sentence, SentenceRoman, SentenceMeaning, WordByWord, Notes, WordAudio, SentenceAudio, AudioInfo …) so templates stay modular, as in Kaishi.
- New deck, model, and preset IDs; the alphabet deck's 1930710621–1930710623 are never reused.
- Note GUIDs derive from stable entry identifiers so corrections preserve review history.
- One recognition card per note; no automatic reverse cards.
- A 30-card pilot and the full package share note and model identities; importing the full deck adds the remaining entries without replacing pilot scheduling.
- Reproducible from versioned data, `uv.lock`, and cached media manifests. Fonts and audio are packaged locally.

### Study preset

| Setting | Default |
| --- | --- |
| New cards per day | 3 |
| Reviews per day | 9,999, so a low cap does not hide due reviews |
| New-card gather order | Ascending position |
| New-card sort order | Order gathered |
| New/review order | Reviews before new cards |
| Learning steps | 1 minute, 10 minutes |
| FSRS | Preserve the user's global setting; 90% desired retention if applicable |

Assign a dedicated **Thai From Zero 1.5K · 3 a day** preset. Verify actual settings after import, because preset import behaviour varies by client.

## 9. Validation and acceptance criteria

### Curriculum and content

- Exactly 1,500 complete notes and 1,500 recognition cards in the full package; exactly 30 in the pilot.
- No empty required fields; unique stable identifiers; no duplicate Thai targets (homographs need distinct senses and IDs).
- Every target appears in its example as its own highlighted token; joined tokens equal the sentence.
- At least 90% of post-introduction examples introduce only the target; the measured rate and every exception are published. No hidden later headword through segmentation.
- Every token is a deck word, an allowlisted item, or an explicitly glossed extra.
- Paiboon/RTGS/IPA present for every headword; tone count equals syllable count; rule-engine tones agree with Wiktionary tones or the syllable is marked irregular.
- A seeded random **spot-check of 50 notes** reviewed by hand (meaning, example naturalness, translation, segmentation, romanisation, tones, classifier, audio label and source), with findings and fixes recorded in `docs/SPOT_CHECK.md`.
- Native-speaker proofreading and pronunciation review are recorded separately from automated validation and remain pending until done.

### Audio and archives

- Every word and example audio reference resolves to a packaged file; every distinct file decodes in full (ffprobe/ffmpeg); durations are plausible and checksums match the manifest.
- Human/synthetic labels agree with the manifest; human clips match the exact text.
- Package archives pass ZIP integrity checks; SHA-256 checksums are published.

### Anki behaviour

- Import into a disposable collection with Anki's actual backend (`anki==26.9.3`, run in a Debian container because its wheel needs glibc ≥ 2.35) and render every card.
- Front has no audio and no answer; back has word and sentence audio tags; replay controls are separate.
- Verify the three-a-day preset and that the first new cards follow teaching order.
- Pilot → full upgrade: review a pilot card, import the full package; history is intact and 1,470 cards are added. Re-import creates no duplicates.
- Validation never opens a personal collection.

### Visual and beginner experience

- Render every card at 320 px, 390 px, and desktop widths, in light and dark modes, with headless Chromium; no horizontal overflow; bundled fonts load; Thai marks are not clipped.
- Measure colour contrast of text and highlights in both modes.
- Actually play representative word and sentence recordings in the browser.
- Include screenshots from the implemented templates.
- AnkiDroid/AnkiMobile testing is recorded only if performed on those clients; otherwise it is reported as pending.

## 10. Licences

| Material | Licence | Use |
| --- | --- | --- |
| Pipeline code | MIT (this repository) | — |
| Authored entries: meanings, examples, translations, notes | CC BY-SA 4.0 (this repository) | Written for this deck, informed by the dictionaries below |
| Wiktionary/kaikki data: pronunciations, classifiers, cross-check glosses | CC BY-SA 4.0 and GFDL; attribution to Wiktionary contributors | Romanisation, IPA, classifier checks |
| Lingopolo recordings and any Lingopolo sentence/translation used | CC BY-NC-SA 4.0; attribution “Lingopolo” with the entry URL | Human audio; non-commercial personal use |
| Tatoeba sentences / recordings | CC BY 2.0 FR / CC BY 4.0 with contributor attribution | Example sentences and human audio |
| Lingua Libre / Commons recordings | Per file (usually CC BY-SA 4.0); speaker attribution | Word-audio fallback |
| TNC and TTC frequency lists (PyThaiNLP) | CC0 1.0 | Ranking only |
| OpenSubtitles counts (FrequencyWords) | CC BY-SA 4.0 | Ranking only |
| Edge TTS output | Generated through Microsoft's Edge online service; Microsoft's terms apply; personal, non-commercial study | Labelled synthetic gap audio |
| Noto fonts | SIL Open Font License 1.1 | Bundled fonts |

The package is a collection of separately licensed components; each keeps its licence, and attribution is carried per file in the media manifest and per note in the audio/source field. Because of the NC component, the package is for personal, non-commercial use. Every source is recorded in `SOURCES.md` and `licenses/`.

## 11. Deliverables

| Artifact | Contents |
| --- | --- |
| Full `.apkg` (GitHub release asset) | All 1,500 entries, templates, fonts, and offline audio |
| 30-card pilot `.apkg` | First 30 entries with identities shared with the full deck |
| Start Here guide | First session, settings, grading, romanisation toggle, tones/classes refresher, pacing |
| Offline card preview | Every card, searchable, light/dark, phone and desktop |
| Ordered word list (`docs/WORDS.md`) | All entries in teaching order with meanings and examples |
| Design and research documentation | Decisions, comparisons, source links, scope, limitations |
| Media manifest | Provenance, licences, checksums, processing, actual human/synthetic coverage |
| Validation report and spot-check | Automated results, native Anki checks, rendered evidence, 50-note review, pending human/device review |
| `SOURCES.md` and `licenses/` | Every source with licence and attribution |

Source, design, and the ordered word list are published in this private repository. Large packages are attached to a private GitHub release (they are too large for git).

## 12. Implementation sequence

1. **Research and candidate audit** (done for this plan): source adapters, ranked candidates, Lingopolo index, tested audio sources.
2. **Selection and order**: choose and order 1,500 entries; record inclusions, exclusions, and corpus ranks.
3. **Authoring**: meanings, classifiers, notes, and segmented examples under the vocabulary constraint, preferring human-recorded sentences that fit.
4. **Pronunciation**: Wiktionary data, syllable/tone/class analysis, rule cross-check, overrides.
5. **Audio**: human matches first, then synthesis; processing; manifest; missing-media report.
6. **Package**: note type, templates, preset, pilot and full packages, previews, guide, word list.
7. **Validation**: automated checks, native Anki import in a disposable profile, visual and playback checks, 50-note spot-check; fix concrete failures and rebuild.
8. **Publication**: push source and documentation; release `v1.0.0` with the packages and checksums; report actual audio coverage and remaining review.

The owner imports the released package into his own Anki profile; this build machine has no personal collection, so live import is not part of this repository's checks.

## 13. Completion definition

The deck is complete when the full 1,500-entry package and pilot are built, the checks above pass, documentation and the complete word list are published, and `v1.0.0` is released with the package attached. Pending native-speaker and device review is stated plainly.
