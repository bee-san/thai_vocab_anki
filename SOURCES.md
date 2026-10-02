# Sources, licences and attribution

Every external source used by this project, what it is used for, its licence, and how it is credited. Retrieval details (URL, date, size, SHA-256) are in [data/sources/provenance.json](data/sources/provenance.json); per-recording attribution is in [data/media-manifest.json](data/media-manifest.json) and on each card. Licence texts and notices are in [licenses/](licenses/).

The packaged deck is a collection of separately licensed parts. Because some recordings and sentences are CC BY-NC-SA 4.0, **the deck as a whole is for personal, non-commercial use**, and adaptations of those parts must be shared under the same licence.

## Content in the deck

| Source | Used for | Licence | Attribution |
| --- | --- | --- | --- |
| This project (word selection and order, meanings, notes, authored example sentences and translations) | Card text | CC BY-SA 4.0 | Thai From Zero 1.5K contributors |
| [Lingopolo Thai](https://lingopolo.org/thai/dictionary) recordings | Human word audio and human sentence audio | [CC BY-NC-SA 4.0](https://lingopolo.org/copyright-information) | "Lingopolo" with the entry URL, on the card and in the manifest. The site states that recordings without an external reference were most probably made by Lingopolo; speakers are not named |
| Lingopolo example sentences (Thai text) | Example sentences that match a Lingopolo recording (the card's English translation is our own) | CC BY-NC-SA 4.0 | Entry URL on the card (sentence audio label) and in the manifest |
| [Tatoeba](https://tatoeba.org/) sentences | Example sentences that match a Tatoeba recording | [CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/) | Sentence URL on the card and in the manifest |
| Tatoeba recordings (contributors ThaiVoice, TonySpeaks) | Human sentence audio | CC BY 4.0 (only recordings with this licence are used; 133 unlicensed Thai recordings are excluded) | Contributor name and audio ID on the card and in the manifest |
| [Wiktionary](https://en.wiktionary.org/) via the [kaikki.org](https://kaikki.org/dictionary/Thai/) extract (wiktextract), dump of 28 September 2026 | Paiboon-style romanisation, Royal Institute (RTGS) romanisation, IPA, phonemic respellings, classifier cross-checks | CC BY-SA 4.0 and GFDL | "Wiktionary" with a link to the entry on every card |
| [Wikimedia Commons](https://commons.wikimedia.org/) / [Lingua Libre](https://lingualibre.org/) recordings | Word audio fallback (only speakers whose Commons user page declares native Thai) | Per file (CC BY-SA) | Speaker and file page in the manifest; none qualified in v1.0.0 |
| Microsoft Edge online text-to-speech via [edge-tts](https://github.com/rany2/edge-tts) 7.2.8, voices `th-TH-PremwadeeNeural` and `th-TH-NiwatNeural` | Synthetic audio for words and sentences without a matching human recording | Generated output; Microsoft's service terms apply; used for personal, non-commercial study | Labelled "Synthetic voice · Edge TTS Premwadee/Niwat" on every card and in the manifest |
| [Noto Sans Thai Looped, Noto Sans Thai, Noto Sans](https://github.com/notofonts) | Bundled fonts | SIL Open Font License 1.1 | [licenses/NotoThai-OFL.txt](licenses/NotoThai-OFL.txt), [licenses/NotoSans-OFL.txt](licenses/NotoSans-OFL.txt) |

## Data used to build the deck (not shipped in the package)

| Source | Used for | Licence |
| --- | --- | --- |
| Thai National Corpus word counts, `tnc_freq.txt` in [PyThaiNLP 5.3.8](https://github.com/PyThaiNLP/pythainlp/blob/v5.3.8/pythainlp/corpus/corpus_license.md) | Written-register frequency | CC0 1.0 |
| Thai Textbook Corpus word counts, `ttc_freq.txt` (PyThaiNLP) | Textbook frequency | CC0 1.0 |
| [FrequencyWords](https://github.com/hermitdave/FrequencyWords) OpenSubtitles 2018 `th_50k` | Spoken-register frequency | Content CC BY-SA 4.0 (code MIT) |
| [Wiktionary: top 2000 Thai words from Chula University](https://en.wiktionary.org/wiki/Wiktionary:Frequency_lists/Thai_Chula) and [200 basic Thai words](https://en.wiktionary.org/wiki/Appendix:200_basic_Thai_words) | Cross-checks of the candidate list | CC BY-SA 4.0 |
| [PyThaiNLP](https://github.com/PyThaiNLP/pythainlp) 5.3.8 (`newmm` segmentation, `dict` syllables) | Re-segmenting subtitle phrases; syllable splitting; checking examples | Code Apache 2.0; word list CC0 |
| [genanki](https://github.com/kerrickstaley/genanki) 0.13.1 | Package building | MIT |
| [Anki](https://apps.ankiweb.net/) 26.9.3 Python backend | Native import validation (disposable collections only) | AGPL-3.0 |
| ffmpeg 7.0.2 static build | Audio trimming, normalisation, encoding and decode checks | GPL |

## Considered and not used

| Source | Reason |
| --- | --- |
| ThaiPod101 core word lists | Proprietary terms; no redistribution |
| Forvo | Requests blocked (HTTP 403); API needs credentials; proprietary |
| Pocket Thai Vocabulary (AnkiWeb) | Author retains all rights and asks that the audio not be reused |
| Other AnkiWeb Thai decks (L-Lingo 1000, "1000 Most Common Thai Words", Thai for Beginners) | Compared for design only; no content reused |
| wordfreq | Thai is not supported |
| PyThaiNLP Phupha (Common Crawl) frequencies | Top entries are single letters and fragments |
| Commons recordings by speakers who do not declare native Thai | README §7 native-speaker policy |

## Project licences

- Pipeline code: MIT ([LICENSE](LICENSE)).
- Authored deck text: CC BY-SA 4.0.
- Third-party parts keep their own licences as listed above.
