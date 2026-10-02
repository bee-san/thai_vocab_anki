"""Extract Wiktionary data for the deck's headwords (and any headword inside them).

Reads the full kaikki.org dump (.cache/sources/kaikki-thai.jsonl, see fetch_sources.py)
and writes data/sources/wiktionary-deck.json: for every needed headword, a list of
entries with *aligned* pronunciation lists (phonemic respelling, Paiboon, Royal
Institute/RTGS, IPA), plus part of speech, classifiers and the first glosses.
Licence: CC BY-SA 4.0 and GFDL (Wiktionary contributors).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from th15k.data import load_wordlist  # noqa: E402

DUMP = ROOT / '.cache' / 'sources' / 'kaikki-thai.jsonl'
OUT = ROOT / 'data' / 'sources' / 'wiktionary-deck.json'


def main():
    words = {e.thai for e in load_wordlist()}
    entries: dict[str, list] = {}
    all_heads = set()
    rows = []
    with DUMP.open(encoding='utf-8') as handle:
        for line in handle:
            d = json.loads(line)
            all_heads.add(d['word'])
            rows.append(d)
    needed = {h for h in all_heads if any(h in w for w in words)}
    stats = {'entries': 0, 'misaligned': 0}
    for d in rows:
        word = d['word']
        if word not in needed:
            continue
        phonemic, tags, paiboon, rtgs, ipa, audio = [], [], [], [], [], []
        for s in d.get('sounds', []):
            raw = s.get('raw_tags', [])
            if any('Phonemic' in r for r in raw) and s.get('other'):
                phonemic.append(s['other'])
                tags.append(sorted(set(s.get('tags', []) + [r.lower() for r in raw if r not in ('Phonemic', 'Orthographic/Phonemic')])))
            elif 'Paiboon' in raw:
                paiboon.append(s['roman'])
            elif 'Royal Institute' in raw:
                rtgs.append(s['roman'])
            elif 'ipa' in s:
                ipa.append(s['ipa'])
            if 'audio' in s:
                audio.append(s['audio'])
        if not paiboon:
            continue
        aligned = len(phonemic) == len(paiboon) == len(ipa)
        if not aligned:
            stats['misaligned'] += 1
            n = len(paiboon)
            phonemic = (phonemic + [phonemic[0] if phonemic else word] * n)[:n]
            tags = (tags + [[]] * n)[:n]
            ipa = (ipa + [ipa[0] if ipa else ''] * n)[:n]
        rtgs = (rtgs + [rtgs[0] if rtgs else ''] * len(paiboon))[:len(paiboon)]
        classifiers = [f['form'] for f in d.get('forms', []) if 'classifier' in f.get('tags', [])]
        glosses = [g for s in d.get('senses', [])[:5] for g in s.get('glosses', [])[-1:]]
        entries.setdefault(word, []).append({
            'pos': d.get('pos'), 'phonemic': phonemic, 'phonemic_tags': tags, 'paiboon': paiboon,
            'rtgs': rtgs, 'ipa': ipa, 'aligned': aligned, 'classifiers': classifiers,
            'glosses': glosses, 'audio': audio})
        stats['entries'] += 1
    OUT.write_text(json.dumps(dict(sorted(entries.items())), ensure_ascii=False, indent=0) + '\n', encoding='utf-8')
    stats.update(headwords=len(entries), deck_words=len(words), deck_words_found=len(words & set(entries)))
    print(json.dumps(stats, ensure_ascii=False))


if __name__ == '__main__':
    main()
