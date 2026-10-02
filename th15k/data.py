"""Load the editable curriculum sources into one ordered list of entries.

Sources (all UTF-8, "|"-separated, "#" starts a comment line):
  data/wordlist.txt          one line per entry, in teaching order
  data/examples/*.txt        ID | tokens | translation | sentence note | extras
  data/allowlist.txt         tokens that are free to use (names, punctuation)

Example tokens are separated by single spaces. "_" stands for a real space in the
displayed sentence. A token may carry "#sense" to pick a homograph entry.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
POS_NAMES = {
    'n': 'noun', 'v': 'verb', 'adj': 'adjective', 'adv': 'adverb', 'pron': 'pronoun',
    'part': 'particle', 'prep': 'preposition', 'conj': 'conjunction', 'num': 'number',
    'clf': 'classifier', 'intj': 'interjection', 'det': 'determiner', 'q': 'question word',
    'phr': 'expression', 'aux': 'auxiliary verb'}
SPECIAL = {'_', 'ๆ', '?', '!', ','}
MALE = {'ผม', 'ครับ'}
FEMALE = {'ค่ะ', 'คะ', 'ดิฉัน'}


@dataclass
class Entry:
    position: int
    id: str
    thai: str
    pos: str
    meaning: str
    gloss: str
    classifier: str
    note: str
    tags: list[str]
    tokens: list[str] = field(default_factory=list)
    translation: str = ''
    sentence_note: str = ''
    extras: dict[str, str] = field(default_factory=dict)
    example_file: str = ''

    @property
    def sentence(self) -> str:
        return join_tokens(self.tokens)

    @property
    def pos_name(self) -> str:
        return POS_NAMES[self.pos]


def split_fields(line: str, minimum: int) -> list[str]:
    parts = [p.strip() for p in line.split('|')]
    return parts + [''] * (minimum - len(parts))


def content_lines(path: Path):
    for number, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
        if line.strip() and not line.lstrip().startswith('#'):
            yield number, line


def base(token: str) -> str:
    return token.split('#', 1)[0]


def join_tokens(tokens: list[str]) -> str:
    return ''.join(' ' if t == '_' else base(t) for t in tokens)


def load_wordlist(path: Path = DATA / 'wordlist.txt') -> list[Entry]:
    entries = []
    for _, line in content_lines(path):
        thai_id, pos, meaning, gloss, classifier, note, tags = split_fields(line, 7)[:7]
        if pos not in POS_NAMES:
            raise ValueError(f'Unknown part of speech {pos!r} in: {line}')
        gloss = gloss or re.split(r'[;,(]', meaning)[0].strip()
        entries.append(Entry(len(entries) + 1, thai_id, base(thai_id), pos, meaning, gloss,
                             classifier, note, tags.split()))
    return entries


def load_allowlist(path: Path = DATA / 'allowlist.txt') -> dict[str, dict]:
    allow = {}
    if path.exists():
        for _, line in content_lines(path):
            token, gloss, paiboon, rtgs, kind = split_fields(line, 5)[:5]
            allow[token] = {'gloss': gloss, 'paiboon': paiboon, 'rtgs': rtgs, 'kind': kind}
    return allow


def parse_extras(text: str) -> dict[str, str]:
    extras = {}
    for item in filter(None, (x.strip() for x in text.split(';'))):
        token, _, gloss = item.partition('=')
        extras[token.strip()] = gloss.strip()
    return extras


def load_examples(folder: Path = DATA / 'examples') -> dict[str, dict]:
    examples: dict[str, dict] = {}
    for path in sorted(folder.glob('*.txt')):
        for number, line in content_lines(path):
            entry_id, tokens, translation, note, extras = split_fields(line, 5)[:5]
            if entry_id in examples:
                raise ValueError(f'{path.name}:{number}: duplicate example for {entry_id}')
            examples[entry_id] = {'tokens': tokens.split(' ') if tokens else [], 'translation': translation,
                                  'note': note, 'extras': parse_extras(extras),
                                  'file': f'{path.name}:{number}'}
    return examples


def load_entries(require_examples: bool = False) -> list[Entry]:
    entries = load_wordlist()
    examples = load_examples()
    for entry in entries:
        example = examples.get(entry.id)
        if example:
            entry.tokens = example['tokens']
            entry.translation = example['translation']
            entry.sentence_note = example['note']
            entry.extras = example['extras']
            entry.example_file = example['file']
        elif require_examples:
            raise ValueError(f'No example for {entry.position} {entry.id}')
    unknown = set(examples) - {e.id for e in entries}
    if unknown:
        raise ValueError(f'Examples for unknown IDs: {sorted(unknown)}')
    return entries
