"""Find human-recorded sentences (Lingopolo, CC BY 4.0 Tatoeba) usable as examples.

A recorded sentence fits entry X when it segments completely into deck words (plus
allowlisted names) and X is its newest word: every other word is introduced earlier.
Each sentence can therefore serve exactly one entry. Output (for manual review):
data/human-sentence-candidates.tsv with the current authored example alongside.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from pythainlp.tokenize import Tokenizer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from th15k.data import FEMALE, MALE, load_allowlist, load_entries  # noqa: E402

SRC = ROOT / 'data' / 'sources'
OUT = ROOT / 'data' / 'human-sentence-candidates.tsv'
THAI_ONLY = re.compile(r'^[\u0e01-\u0e4e ?!]+$')


def pool():
    lingopolo = json.loads((SRC / 'lingopolo-index.json').read_text(encoding='utf-8'))['by_thai']
    for thai, items in lingopolo.items():
        item = sorted(items, key=lambda x: x['entry_url'])[0]
        yield 'Lingopolo', thai, item['english'], item['entry_url']
    tatoeba = json.loads((SRC / 'tatoeba-thai.json').read_text(encoding='utf-8'))
    for sid, item in tatoeba.items():
        if any(a['licence'] == 'CC BY 4.0' for a in item['audio']) and item['english']:
            yield 'Tatoeba', item['thai'], item['english'][0], f'https://tatoeba.org/en/sentences/show/{sid}'


def main():
    entries = load_entries()
    allow = load_allowlist()
    by_base = {}
    for e in entries:
        by_base.setdefault(e.thai, e)
    vocab = set(by_base) | set(allow)
    tokenizer = Tokenizer(custom_dict=vocab, engine='newmm', keep_whitespace=True)
    heads = set(by_base)
    rows, seen = [], set()
    for source, thai, english, url in pool():
        text = thai.strip().rstrip('.').strip()
        if text in seen or not THAI_ONLY.match(text) or text in heads or len(text) < 4:
            continue
        seen.add(text)
        raw = tokenizer.word_tokenize(text)
        tokens = []
        for t in raw:
            if t == ' ':
                tokens.append('_')
            elif t.strip():
                tokens.extend(t.strip())  if t.strip() in '?!' else tokens.append(t.strip())
        words = [t for t in tokens if t not in ('_', '?', '!')]
        if len(words) < 2 or any(w not in vocab for w in words):
            continue
        known = [by_base[w] for w in words if w in by_base]
        if not known:
            continue
        newest = max(known, key=lambda e: e.position)
        if sum(1 for e in known if e.position == newest.position) > 1 and len(set(words)) == 1:
            continue
        markers = set(words)
        if markers & MALE and markers & FEMALE:
            continue
        joined = ''.join(words)
        hidden = any(''.join(words[i:j]) in heads for i in range(len(words)) for j in range(i + 2, len(words) + 1)
                     if len(''.join(words[i:j])) <= 12)
        if hidden:
            continue
        rows.append((newest.position, newest.id, source, ' '.join(tokens), english.replace('\t', ' '), url,
                     ' '.join(newest.tokens), newest.translation))
    homographs = {e.thai for e in entries if '#' in e.id}
    meaning_words = {e.id: set(re.findall(r'[a-z]+', e.meaning.lower())) - {'to', 'a', 'the', 'of', 'be', 'or', 'and'}
                     for e in entries}

    def score(row):
        words = [t for t in row[3].split() if t not in ('_', '?', '!')]
        english = set(re.findall(r'[a-z]+', row[4].lower()))
        sense = len(meaning_words[row[1]] & english)
        length = -abs(len(words) - 5)
        return (-sense, -length, row[2] != 'Lingopolo', row[3])
    by_entry: dict[str, list] = {}
    for row in rows:
        by_entry.setdefault(row[1], []).append(row)
    limited = []
    for entry_rows in by_entry.values():
        for row in sorted(entry_rows, key=score)[:6]:
            flag = 'HOMOGRAPH:' + ','.join(sorted(homographs & set(row[3].split()))) if homographs & set(row[3].split()) else ''
            limited.append(row + (flag,))
    rows = sorted(limited)
    header = 'position\tentry\tsource\ttokens\tenglish\turl\tcurrent_tokens\tcurrent_translation\tflag'
    OUT.write_text(header + '\n' + '\n'.join('\t'.join(map(str, r)) for r in rows) + '\n', encoding='utf-8')
    print(json.dumps({'candidates': len(rows), 'entries_with_candidates': len({r[1] for r in rows})}))


if __name__ == '__main__':
    main()
