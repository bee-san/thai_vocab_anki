# Design and teaching decisions

The full plan is in the [README](../README.md); this page records what was built and why.

## Learner and outcome

A beginner who has finished, or nearly finished, the owner's [Thai From Zero](https://github.com/bee-san/thai_anki) reading deck wants an everyday vocabulary for understanding spoken and written Standard Central Thai, studied in a few minutes a day. English explanations; Thai script first; romanisation on request.

## Curriculum

| Stage | Positions | What it covers |
| --- | --- | --- |
| Introduction | 1–100 | Greetings and polite particles, pronouns, yes/no and question words, the most common verbs, numbers 1–5, money and shopping basics, time words, food and drink, family. Very short examples (3.9 words on average) |
| Everyday comprehension | 101–500 | Numbers to ten and beyond, time and days, movement and directions, home, food and cooking, clothes, colours, body and health, school and work, feelings, function words and particles, classifiers |
| Broader recognition | 501–1,500 | Relationships, explanations, events, society and news, nature, travel, media, abstract nouns, and less frequent but useful everyday words |

- **Selection.** 6,000 candidates ranked by spoken (re-segmented OpenSubtitles), textbook (TTC) and written (TNC) frequency, then curated by hand: kept lexicalised compounds (โรงเรียน, ห้องน้ำ, เข้าใจ), dropped names, archaic and royal register, vulgar words and transcription noise, added everyday words the corpora under-rank (days of the week, ผัดไทย, ต้มยำ, แปรงฟัน). Of the deck's 1,495 distinct spellings, 792 are in the top 1,000 candidates, 1,038 in the top 1,500, 1,370 in the top 3,000 and 1,454 in the 6,000; 41 are everyday words outside the ranked list (mostly compounds that segmentation splits, such as วันจันทร์).
- **Order.** Teaching order follows usefulness and example dependencies, not raw frequency: polite particles and pronouns first, then the words needed to make short sentences, then topics. Compounds come right after their parts (ห้อง → ห้องนอน; ข้าง → ข้างใน → ข้างนอก), so no example hides a later word inside a split compound.
- **Homographs.** Five spellings have two cards with different meanings: ผม I/hair, ที่ at/which, คืน night/give back, ใต้ under/south, ถูก cheap/passive. Examples mark the later sense (`ผม#hair`), so the vocabulary check knows which card a token belongs to.
- **Grammar words are cards.** จะ, แล้ว, กำลัง, ก็, ที่, ว่า, การ, ความ, and the particles นะ, สิ, ล่ะ, หรอก, เถอะ, น่ะ are among the most frequent words; their meaning lines describe the function rather than inventing an English equivalent.

## Examples

| Decision | Why |
| --- | --- |
| One short example per entry, stored pre-segmented (`ผม อยาก กิน ข้าว ครับ`) | Thai has no spaces; explicit tokens make the vocabulary check exact and drive the word-by-word breakdown and sentence romanisation |
| After card 100, every example uses only the new word plus earlier words (100% measured; the plan required ≥ 90%) | Each review is comprehensible input with exactly one unknown |
| Native-recorded sentences preferred: a finder lists Lingopolo and Tatoeba sentences that already satisfy the rule for an entry, and reviewers took them where they were at least as good as the authored one | 998 of 1,500 examples now have a human sentence recording |
| Authored sentences for the rest, written to the rule and checked by script | Recorded sentences rarely fit a word's position exactly |
| Male and female speakers alternate; a sentence never mixes ผม/ครับ with ค่ะ/คะ/ดิฉัน; casual sentences without particles too | Teaches both polite registers; selects a synthetic voice of the right gender |
| Translations are our own; notes explain idioms, literal meanings and classifiers in one or two lines | Clear feedback without turning the card into a grammar page |

## Card design

| Decision | How it helps |
| --- | --- |
| Front: large target, sentence with the target bold, underlined and tinted, "What does this mean here?" | One recognition task in context, as in Kaishi; highlighting never relies on colour alone |
| Romanisation behind a tap on both sides (Paiboon-style with tones and vowel length; RTGS labelled as the sign system; sentence romanisation) | Keeps the learner reading Thai; help is one tap away. Plain `<details>` works without JavaScript; a tiny optional script remembers the last choice; one Styling line shows it permanently |
| Answer: meaning first at Anki's scroll anchor, part of speech and classifier, then word and sentence audio | Quick feedback; nouns show how they are counted |
| Each recording labelled Human recording (linked source) or Synthetic voice (engine and voice) | The learner knows what kind of model they imitate |
| "Read as …" line for the 160 words not said as written (ทราบ → ซาบ, สวัสดี → สะ-หวัด-ดี) | Explains irregular spellings instead of applying rules that do not fit |
| Syllable chips: Thai syllable, tone name with a pitch sketch, consonant class | Connects every word to the alphabet deck's tone rules; text labels, not colour |
| Collapsed sections: Word by word; Spelling → tone (the class + live/dead + mark rule for each syllable); More (modern loopless font, IPA, other common pronunciations, frequency, credits) | Depth on demand without crowding reviews |
| Cream/teal light theme and a separately tuned dark theme; contrast measured | Calm, readable, related to the alphabet deck |
| Noto Sans Thai Looped (main), Noto Sans Thai (modern-font line), Noto Sans (Latin, Paiboon diacritics), bundled | Offline, consistent rendering of Thai marks and Paiboon vowels (ɛ ɔ ʉ ə) |
| No images | Most frequent words are abstract or grammatical; inaccurate pictures were Kaishi's most criticised feature |

## Audio

- Words: exact-spelling Lingopolo recording → native-speaker Commons/Lingua Libre recording (speaker's Commons page must declare native Thai) → Edge TTS `th-TH-PremwadeeNeural` (`th-TH-NiwatNeural` for ผม and ครับ).
- Sentences: exact-text Lingopolo or CC BY 4.0 Tatoeba recording → Edge TTS Niwat for male-speaker sentences, Premwadee otherwise.
- Processing: leading and trailing silence trimmed at −45 dB, gain to about −19 dB mean with peaks at or below −1.5 dBFS, mono 44.1 kHz MP3; originals kept in the cache. Lingopolo was crawled once, one connection 1.2 s apart, listing pages only; downloads one at a time; Edge TTS two at a time.

## Daily use

Three new cards a day, reviews first, new cards in ascending position. Introducing all 1,500 takes about 500 study days. The dedicated preset does not change other decks; FSRS stays the user's global choice. The 30-card pilot shares identities with the full deck, so upgrading keeps its reviews.

## Boundaries

This deck builds recognition vocabulary. It does not teach production (English → Thai), formal writing, regional dialects, or tones by ear beyond the recordings. The romanisation is an aid; the alphabet deck remains the way to learn to read. Native review of authored sentences and synthetic audio is still pending.
