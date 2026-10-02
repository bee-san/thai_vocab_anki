"""Rank vocabulary candidates from spoken, textbook and written Thai frequency data.

Inputs (data/sources/, see provenance.json):
  * OpenSubtitles 2018 Thai counts (FrequencyWords). Subtitle "words" are often
    unsegmented phrases, so each entry is re-segmented with PyThaiNLP newmm and its
    count is credited to every dictionary word it contains. Mis-decoded (mojibake)
    entries are dropped.
  * Thai Textbook Corpus (TTC) and Thai National Corpus (TNC) word counts (PyThaiNLP, CC0).
  * Wiktionary's Chula top-2000 list and 200 basic Thai words, as cross-checks.
  * Wiktionary (kaikki.org extract): part of speech, glosses, classifiers, Paiboon,
    Royal Institute (RTGS), IPA and phonemic respelling.

Outputs: data/candidates.tsv (ranked) and data/sources/wiktionary-extract.json
(filtered entries for ranked candidates; the 50 MB dump stays in .cache/).

Frequency informs selection; it does not decide the teaching order on its own.
"""
from __future__ import annotations

import collections
import json
import math
import re
from pathlib import Path

from pythainlp.corpus.common import thai_words
from pythainlp.tokenize import Tokenizer

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'data' / 'sources'
KAIKKI = ROOT / '.cache' / 'sources' / 'kaikki-thai.jsonl'
THAI = re.compile(r'^[\u0e01-\u0e4e]+$')
MOJIBAKE = re.compile(r'เ[ธน][\u0e01-\u0e1f]')
WEIGHTS = {'subtitles': 0.40, 'textbook': 0.35, 'written': 0.25}
TONE = {'˧': 'mid', '˨˩': 'low', '˥˩': 'falling', '˦˥': 'high', '˩˩˦': 'rising'}


def load_kaikki() -> dict[str, dict]:
    entries: dict[str, dict] = {}
    with KAIKKI.open(encoding='utf-8') as handle:
        for line in handle:
            d = json.loads(line)
            word = d['word']
            item = entries.setdefault(word, {'pos': [], 'senses': [], 'classifiers': [], 'sounds': {},
                                             'audio': [], 'tags': set(), 'examples': []})
            pos = d.get('pos')
            if pos not in item['pos']:
                item['pos'].append(pos)
            for form in d.get('forms', []):
                if 'classifier' in form.get('tags', []) and form['form'] not in item['classifiers']:
                    item['classifiers'].append(form['form'])
            for sense in d.get('senses', [])[:6]:
                gloss = '; '.join(sense.get('glosses', [])[-1:])
                tags = sense.get('tags', [])
                item['tags'].update(tags)
                if gloss:
                    item['senses'].append({'pos': pos, 'gloss': gloss, 'tags': tags})
                for ex in sense.get('examples', [])[:2]:
                    if ex.get('translation') and ex.get('text') and '\n' not in ex['text']:
                        item['examples'].append({'thai': ex['text'], 'roman': ex.get('roman'),
                                                 'english': ex['translation']})
            sounds = item['sounds']
            for s in d.get('sounds', []):
                raw = s.get('raw_tags', [])
                if 'Paiboon' in raw:
                    sounds.setdefault('paiboon', [])
                    if s['roman'] not in sounds['paiboon']:
                        sounds['paiboon'].append(s['roman'])
                elif 'Royal Institute' in raw:
                    sounds.setdefault('rtgs', [])
                    if s['roman'] not in sounds['rtgs']:
                        sounds['rtgs'].append(s['roman'])
                elif 'ipa' in s:
                    sounds.setdefault('ipa', [])
                    if s['ipa'] not in sounds['ipa']:
                        sounds['ipa'].append(s['ipa'])
                elif any('Phonemic' in r for r in raw) and s.get('other'):
                    key = 'phonemic_colloquial' if ('colloquial' in s.get('tags', []) + raw or 'informal' in s.get('tags', [])) else 'phonemic'
                    sounds.setdefault(key, [])
                    if s['other'] not in sounds[key]:
                        sounds[key].append(s['other'])
                if 'audio' in s and s['audio'] not in item['audio']:
                    item['audio'].append(s['audio'])
    for item in entries.values():
        item['tags'] = sorted(item['tags'])
    return entries


def read_counts(path: Path) -> collections.Counter:
    counts = collections.Counter()
    for line in path.read_text(encoding='utf-8').splitlines():
        parts = line.split('\t') if '\t' in line else line.rsplit(' ', 1)
        if len(parts) == 2 and parts[1].strip().isdigit():
            counts[parts[0].strip()] += int(parts[1])
    return counts


def subtitle_counts(dictionary: set[str]) -> collections.Counter:
    tokenizer = Tokenizer(custom_dict=set(thai_words()) | dictionary, engine='newmm')
    counts = collections.Counter()
    for phrase, count in read_counts(SRC / 'opensubtitles_th_50k.txt').items():
        if not THAI.match(phrase) or MOJIBAKE.search(phrase):
            continue
        pieces = tokenizer.word_tokenize(phrase)
        known = [p for p in pieces if p in dictionary]
        if sum(map(len, known)) < 0.8 * len(phrase):
            continue  # mostly unknown material: names, noise, or mis-segmentation
        for piece in known:
            counts[piece] += count
    return counts


def ranks(counts: collections.Counter) -> dict[str, int]:
    return {w: i for i, (w, _) in enumerate(counts.most_common(), 1)}


def wiki_list(path: Path) -> list[str]:
    text = path.read_text(encoding='utf-8')
    found = re.findall(r'\[\[([^\]|#]+)', text) + re.findall(r'\{\{l\|th\|([^}|]+)', text)
    return [w for w in found if THAI.match(w)]


def main():
    kaikki = load_kaikki()
    dictionary = {w for w in kaikki if THAI.match(w)}
    sources = {'subtitles': subtitle_counts(dictionary),
               'textbook': read_counts(SRC / 'ttc_freq.txt'),
               'written': read_counts(SRC / 'tnc_freq.txt')}
    totals = {k: sum(v.values()) for k, v in sources.items()}
    rank = {k: ranks(v) for k, v in sources.items()}
    chula = {w: i for i, w in enumerate(wiki_list(SRC / 'wiktionary_chula_top2000.wiki'), 1)}
    basic = set(wiki_list(SRC / 'wiktionary_200_basic_thai_words.wiki'))
    scores = {}
    for word in set().union(*sources.values()) | set(chula) | basic:
        if not THAI.match(word) or word not in kaikki:
            continue
        score = 0.0
        for name, weight in WEIGHTS.items():
            fpm = sources[name][word] / totals[name] * 1e6
            score += weight * math.log10(1 + fpm)
        scores[word] = score
    ordered = sorted(scores, key=lambda w: (-scores[w], w))[:6000]
    rows, extract = [], {}
    for i, word in enumerate(ordered, 1):
        k = kaikki[word]
        extract[word] = k
        flags = []
        if k['pos'] == ['name'] or set(k['pos']) <= {'name', 'character', 'prefix', 'suffix', 'romanization'}:
            flags.append('name/affix-only')
        if {'archaic', 'obsolete', 'dated'} & set(k['tags']):
            flags.append('archaic-sense')
        if not k['sounds'].get('paiboon'):
            flags.append('no-pronunciation')
        gloss = k['senses'][0]['gloss'] if k['senses'] else ''
        rows.append([str(i), word, f'{scores[word]:.3f}',
                     str(rank['subtitles'].get(word, '')), str(rank['textbook'].get(word, '')),
                     str(rank['written'].get(word, '')), str(chula.get(word, '')), 'y' if word in basic else '',
                     ','.join(p for p in k['pos'] if p), (k['sounds'].get('paiboon') or [''])[0],
                     gloss.replace('\t', ' ')[:90], ','.join(flags)])
    header = ['rank', 'thai', 'score', 'subtitle_rank', 'textbook_rank', 'written_rank', 'chula2000_rank',
              'basic200', 'pos', 'paiboon', 'first_gloss', 'flags']
    (ROOT / 'data' / 'candidates.tsv').write_text('\n'.join('\t'.join(r) for r in [header] + rows) + '\n', encoding='utf-8')
    (SRC / 'wiktionary-extract.json').write_text(json.dumps(extract, ensure_ascii=False, indent=0) + '\n', encoding='utf-8')
    missing_basic = sorted(w for w in basic if w not in scores)
    print(json.dumps({'kaikki_headwords': len(kaikki), 'ranked': len(scores), 'written_rows': len(rows),
                      'subtitle_types': len(sources['subtitles']), 'basic200_found': len(basic),
                      'basic200_not_ranked': missing_basic, 'chula_found': len(chula)}, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
