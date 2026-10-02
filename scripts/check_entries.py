"""Check example sentences against the teaching order.

Usage: python scripts/check_entries.py [--range 301-500] [--quiet]

Errors (must be fixed):
  * missing example or translation; target not present as its own token
  * a token that is neither a deck word, an allowlisted item, nor glossed in "extras"
  * adjacent tokens that spell a deck headword (segmentation hiding a word)
  * a sentence mixing male (ผม, ครับ) and female (ค่ะ, คะ, ดิฉัน) speaker markers
  * digits, Latin letters or stray spaces inside Thai tokens
Exceptions (allowed, counted): a deck word that is introduced later, or a glossed
non-deck word. After position 100, at least 90% of examples must have none.
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from th15k.data import FEMALE, MALE, SPECIAL, base, load_allowlist, load_entries  # noqa: E402

INTRO = 100
THAI_TOKEN = re.compile(r'^[\u0e01-\u0e4e]+$')


def analyse(entries, allow):
    by_id = {e.id: e for e in entries}
    by_base: dict[str, list] = collections.defaultdict(list)
    for e in entries:
        by_base[e.thai].append(e)
    heads = set(by_base)
    longest = max(map(len, heads))
    results = []
    for e in entries:
        errors, later, extras_used = [], [], []
        toks = e.tokens
        if not toks:
            errors.append('no example')
        if toks and not e.translation:
            errors.append('no translation')
        if e.translation and re.search(r'[\u0e00-\u0e7f]', e.translation):
            errors.append('Thai script in translation')
        target_hits = [t for t in toks if t == e.id or ('#' not in e.id and '#' not in t and t == e.thai)]
        if toks and not target_hits:
            errors.append(f'target {e.id} is not a token')
        for t in toks:
            if t in SPECIAL or t in allow:
                continue
            b = base(t)
            if not THAI_TOKEN.match(b):
                errors.append(f'bad token {t!r}')
                continue
            if '#' in t:
                ref = by_id.get(t)
                if not ref:
                    errors.append(f'unknown sense {t}')
                    continue
            else:
                ref = by_id.get(b) or (by_base[b][0] if b in by_base else None)
            if ref is None:
                if b in e.extras:
                    extras_used.append(b)
                else:
                    errors.append(f'not a deck word and not glossed: {b}')
                continue
            if ref.position > e.position:
                later.append((b, ref.position))
            elif ref.position == e.position and ref.id != e.id:
                errors.append(f'token {t} resolves to itself oddly')
        # Adjacent tokens must not spell a deck headword.
        bases = [base(t) for t in toks]
        for i in range(len(bases)):
            joined = bases[i]
            for j in range(i + 1, len(bases)):
                if bases[j] in SPECIAL:
                    break
                joined += bases[j]
                if len(joined) > longest:
                    break
                if joined in heads:
                    errors.append(f'hidden headword {"|".join(bases[i:j + 1])} → {joined} (#{by_base[joined][0].position})')
        markers = set(bases)
        if markers & MALE and markers & FEMALE:
            errors.append('mixes male and female speaker markers')
        for token in e.extras:
            if token not in bases:
                errors.append(f'extra gloss for absent token {token}')
        results.append({'position': e.position, 'id': e.id, 'errors': errors, 'later': later,
                        'extras': extras_used, 'tokens': len([t for t in toks if t not in SPECIAL]),
                        'file': e.example_file})
    return results


def summarise(results):
    post = [r for r in results if r['position'] > INTRO and not r['errors']]
    clean = [r for r in post if not r['later'] and not r['extras']]
    rate = len(clean) / len(post) if post else 0.0
    return {'checked': len(results), 'with_errors': sum(bool(r['errors']) for r in results),
            'post_intro_examples': len(post), 'post_intro_only_target': len(clean),
            'only_target_rate': round(rate, 4),
            'intro_exceptions': sum(bool(r['later'] or r['extras']) for r in results if r['position'] <= INTRO),
            'post_intro_exceptions': len(post) - len(clean)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--range', default='')
    parser.add_argument('--quiet', action='store_true')
    parser.add_argument('--json', default='')
    args = parser.parse_args()
    entries = load_entries()
    allow = load_allowlist()
    results = analyse(entries, allow)
    lo, hi = 1, len(entries)
    if args.range:
        lo, hi = (int(x) for x in args.range.split('-'))
    shown = [r for r in results if lo <= r['position'] <= hi]
    for r in shown:
        if r['errors']:
            print(f"ERROR {r['position']} {r['id']} [{r['file']}]: " + '; '.join(r['errors']))
        elif (r['later'] or r['extras']) and not args.quiet:
            later = ', '.join(f'{w}(#{p})' for w, p in r['later'])
            extra = ', '.join(r['extras'])
            print(f"NEW   {r['position']} {r['id']}: later={later} extras={extra}")
    summary = summarise(shown)
    print(json.dumps(summary, ensure_ascii=False))
    if args.json:
        Path(args.json).write_text(json.dumps({'summary': summarise(results), 'entries': results},
                                              ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    if summary['with_errors']:
        sys.exit(1)


if __name__ == '__main__':
    main()
