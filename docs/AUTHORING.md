# Authoring example sentences

Each vocabulary entry has exactly one example. Examples live in `data/examples/NNNN-NNNN.txt`, one line per entry, in teaching order:

```
ID | tokens | English translation | sentence note | extras
```

- **ID**: the first column of `data/wordlist.txt` (for example `กิน`, `ผม#hair`). Never edit `wordlist.txt` while authoring.
- **tokens**: the Thai sentence split into words with single spaces: `ผม อยาก กิน ข้าว ครับ`. The card shows the tokens joined without spaces. Use `_` for a real space (rare, between clauses) and `ๆ` as its own token (`ช้า ๆ`).
- **translation**: natural English with the meaning the sentence has in context.
- **sentence note** (optional): one short sentence when something in the example needs explaining (an idiom, a literal meaning, a classifier, an unusual sense). Leave empty otherwise.
- **extras** (normally empty): `token=gloss; token=gloss` for a token that is *not* a deck word. Avoid this; it counts as an exception.

## The vocabulary rule

An example for entry N may use only:

1. the target itself;
2. deck words with a position smaller than N;
3. allowlisted names (`data/allowlist.txt`), `ๆ`, `_`.

Run `python scripts/show_batch.py 301-500` to see the words available at the start of a batch and the entries to write. Inside the batch, each entry may also use the entries above it.

Further rules, all enforced by `python scripts/check_entries.py --range 301-500`:

- Every token must be a deck word (or allowlisted). Split compounds only when the compound is **not** a deck word; when it is, write it as one token (`ห้องน้ำ`, never `ห้อง น้ำ`). The checker reports a "hidden headword" when adjacent tokens spell any deck word.
- Homographs use a sense suffix: `ผม#hair` for "hair", `ที่#which` for the linking "that/which/who", `ถูก#passive` for the passive marker, `คืน#return` for "give back", `ใต้#south` for "south". Plain `ผม`, `ที่`, `ถูก`, `คืน`, `ใต้` mean "I (male)", "at", "cheap", "night", "under". Do not use the linking ที่ before `ที่#which` is introduced; rephrase instead.
- The target must appear as its own token (the card highlights it).
- Speaker consistency: a sentence never mixes male markers (ผม, ครับ) with female markers (ค่ะ, คะ, ดิฉัน). The audio voice is chosen from them.
- No digits or Latin letters. Write numbers as Thai words (สาม, ยี่สิบ).
- "Later" words (position greater than N) are exceptions. After position 100, at least 90% of all examples must have none; aim for zero, and never more than 3 in a batch of 200.

## Style

- Standard Central Thai as spoken politely in everyday life. Prefer common, reusable patterns over clever ones. Natural sentences only; never force odd Thai to pass the checker.
- Use the entry's primary meaning (the `meaning` column).
- Keep sentences short: usually 3–8 tokens, at most about 12.
- Mix statements, questions, requests and short exchanges. Use ครับ / ค่ะ / คะ in many but not all sentences, and vary male and female speakers. Casual sentences without particles are fine.
- Pronouns are often dropped in Thai; that is natural.
- Translations: idiomatic English, not word-for-word; keep the tense the context implies.
- Adult, everyday topics: home, food, work, travel, family, feelings, news, stories. No vulgarity.

## Examples of good lines

```
ห้องน้ำ | ห้องน้ำ อยู่ ที่ไหน ครับ | Where is the bathroom? | |
ช้า | พูด ช้า ๆ หน่อย ได้ ไหม คะ | Could you speak a bit more slowly? | ช้าๆ "slowly": ๆ repeats the word. |
ห้องนอน | บ้าน นี้ มี ห้องนอน สาม ห้อง ค่ะ | This house has three bedrooms. | ห้อง is also the classifier for rooms. |
```

## Preferring human-recorded sentences

`python scripts/find_human_sentences.py` writes `data/human-sentence-candidates.tsv`: Lingopolo and CC BY 4.0 Tatoeba sentences that have a native recording, segment completely into deck words, and whose newest word is the entry (so they already satisfy the vocabulary rule). When a candidate is at least as good as the authored example, use it; its recording then becomes the sentence audio.

- Copy the candidate's Thai **exactly**. The recording must match the text character for character. You may only drop `?`, `!` and `_` tokens (Thai rarely writes them; matching ignores them), add a sense suffix (`ที่#which`, `ผม#hair`, `ถูก#passive`, `คืน#return`, `ใต้#south`) where that sense is meant, or re-split tokens without changing characters.
- Good candidates: natural, everyday, show the entry's primary meaning, at most about ten words. Skip dictionary-style fragments ("to be possible"), odd or overly specific content, and sentences whose meaning of the target differs from the card.
- Write your own natural English translation for the meaning in context (no "(male polite form)" labels).
- Keep or adapt the sentence note so it still fits the new example.
