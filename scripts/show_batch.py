"""Print what an author needs for a batch: the entries to write and the words already introduced.

Usage: python scripts/show_batch.py 301-500
Words are listed as position:ID(gloss). An example for entry N may use the target and
any word with a smaller position (plus allowlisted names, ๆ and _ for a space).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from th15k.data import load_allowlist, load_wordlist  # noqa: E402


def main():
    lo, hi = (int(x) for x in sys.argv[1].split('-'))
    entries = load_wordlist()
    print(f'# Vocabulary introduced before position {lo} (usable by every entry in the batch):')
    print(' '.join(f'{e.position}:{e.id}({e.gloss})' for e in entries[:lo - 1]))
    print()
    print('# Allowlisted names: ' + ', '.join(f'{k} = {v["gloss"]}' for k, v in load_allowlist().items()))
    print()
    print(f'# Entries {lo}-{hi} to write (each may also use the earlier entries of this list):')
    for e in entries[lo - 1:hi]:
        extra = f' | classifier {e.classifier}' if e.classifier else ''
        note = f' | note: {e.note}' if e.note else ''
        print(f'{e.position} | {e.id} | {e.pos_name} | {e.meaning}{extra}{note}')


if __name__ == '__main__':
    main()
