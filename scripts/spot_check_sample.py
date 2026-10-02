"""Print a seeded random sample of notes for the hand spot-check (docs/SPOT_CHECK.md).

Usage: python scripts/spot_check_sample.py [--seed 20261002] [--n 50]
"""
from __future__ import annotations

import argparse
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--seed', type=int, default=20261002)
    parser.add_argument('--n', type=int, default=50)
    args = parser.parse_args()
    notes = json.loads((ROOT / 'build' / 'notes.json').read_text(encoding='utf-8'))
    sample = sorted(random.Random(args.seed).sample(range(len(notes)), args.n))
    strip = lambda s: re.sub(r'<[^>]+>', '', s)  # noqa: E731
    for i in sample:
        n = notes[i]
        tones = ' '.join(f'{s["thai"]}:{s["tone"]}/{s.get("klass", "?")}' for s in n['syllables'])
        print(f'#{n["position"]} {n["id"]} [{n["pos_name"]}] = {n["meaning"]}'
              + (f' | clf {n["classifier"]}' if n['classifier'] else ''))
        print(f'   pron: {n["paiboon"]} | RTGS {n["rtgs"]} | {n["ipa"]}' + (f' | read as {n["read_as"]}' if n['read_as'] else '')
              + (f' | also {n["alternates"]}' if n['alternates'] else ''))
        print(f'   tones: {tones}')
        print(f'   ex: {" ".join(n["tokens"])} = {n["translation"]}')
        print(f'   ex roman: {n["sentence_roman"]}')
        if n['notes_html']:
            print(f'   notes: {strip(n["notes_html"])}')
        wa, sa = n['word_audio'], n['sentence_audio']
        print(f'   audio: word {wa["type"]} {wa.get("voice") or wa["provider"]} {wa["duration_seconds"]}s'
              + (f' ["{wa.get("source_english", "")}"]' if wa['type'] == 'human' else '')
              + f' | sentence {sa["type"]} {sa.get("voice") or sa["provider"]} {sa["duration_seconds"]}s'
              + (f' ["{sa.get("source_english", "")}"]' if sa['type'] == 'human' else '') + f' | speaker {n["speaker"]}')
    print('sample positions:', [notes[i]['position'] for i in sample])


if __name__ == '__main__':
    main()
