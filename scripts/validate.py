"""Automated validation of the built deck (content, pronunciation, audio, packages).

Run after deck.py. Writes build/validation-report.json and exits non-zero on failure.
Checks (README §9):
  * exactly 1,500 notes / cards (30 in the pilot); unique IDs and GUIDs; no duplicate targets
  * no empty required fields; target highlighted in its sentence; tokens join to the sentence
  * vocabulary rule: >= 90% of examples after position 100 introduce only the target, no
    hidden headwords, every token known (scripts/check_entries.py)
  * Paiboon/RTGS/IPA present; tone count = syllable count; every tone explained or flagged
  * every audio reference resolves; every distinct file fully decodes (ffmpeg); durations
    plausible; checksums match the manifest; human/synthetic labels match the manifest;
    human sentence clips match the exact sentence text
  * APKG ZIP integrity, media map, model/deck identities
"""
from __future__ import annotations

import collections
import concurrent.futures
import hashlib
import json
import re
import sqlite3
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'scripts'))
from check_entries import analyse, summarise  # noqa: E402
from deck import CONFIG_ID, DECK_ID, FULL, MODEL_ID, PILOT, fields  # noqa: E402
from fetch_audio import normal  # noqa: E402
from th15k.data import load_allowlist, load_entries  # noqa: E402
from th15k.templates import FIELDS  # noqa: E402

BUILD = ROOT / 'build'
MEDIA = ROOT / 'media'
REQUIRED = ['ID', 'Position', 'Thai', 'Meaning', 'PartOfSpeech', 'Paiboon', 'RTGS', 'IPA', 'Syllables', 'ToneRules',
            'Sentence', 'SentenceRoman', 'SentenceMeaning', 'WordByWord', 'WordAudio', 'SentenceAudio',
            'WordAudioInfo', 'SentenceAudioInfo', 'Frequency', 'Stage', 'Credits']
ALPHABET_IDS = {1930710621, 1930710622, 1930710623}


class Report:
    def __init__(self):
        self.checks, self.failures = {}, []

    def check(self, name, ok, detail=None):
        self.checks[name] = {'ok': bool(ok), **({'detail': detail} if detail is not None else {})}
        if not ok:
            self.failures.append(name)


def decode(path: Path):
    result = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 'null', '-'], capture_output=True, text=True)
    probe = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration,format_name', '-of', 'json', str(path)],
                           capture_output=True, text=True)
    info = json.loads(probe.stdout or '{}').get('format', {})
    return path.name, result.returncode == 0 and not result.stderr.strip(), float(info.get('duration', 0)), info.get('format_name')


def inspect_apkg(path: Path, expected_notes: int, r: Report, label: str):
    with zipfile.ZipFile(path) as z:
        r.check(f'{label}: zip integrity', z.testzip() is None)
        names = set(z.namelist())
        media = json.loads(z.read('media'))
        r.check(f'{label}: media map entries present', all(k in names for k in media), len(media))
        r.check(f'{label}: no duplicate media names', len(media) == len(set(media.values())))
        empty = [v for k, v in media.items() if not z.read(k)]
        r.check(f'{label}: no empty media', not empty, empty[:5])
        collection = 'collection.anki21' if 'collection.anki21' in names else 'collection.anki2'
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / 'c.db'
            db_path.write_bytes(z.read(collection))
            db = sqlite3.connect(db_path)
            notes = db.execute('select count(*) from notes').fetchone()[0]
            cards = db.execute('select count(*) from cards').fetchone()[0]
            mids = {m for (m,) in db.execute('select distinct mid from notes')}
            dids = {d for (d,) in db.execute('select distinct did from cards')}
            dues = [d for (d,) in db.execute('select due from cards order by due')]
            dconf = json.loads(db.execute('select dconf from col').fetchone()[0])
            db.close()
        r.check(f'{label}: notes', notes == expected_notes, notes)
        r.check(f'{label}: cards', cards == expected_notes, cards)
        r.check(f'{label}: model and deck ids', mids == {MODEL_ID} and dids == {DECK_ID}, {'models': list(mids), 'decks': list(dids)})
        r.check(f'{label}: new-card order = teaching order', dues == list(range(1, expected_notes + 1)))
        preset = dconf.get(str(CONFIG_ID), {})
        r.check(f'{label}: preset 3/day, 9999 reviews, reviews first',
                preset.get('new', {}).get('perDay') == 3 and preset.get('rev', {}).get('perDay') == 9999
                and preset.get('newMix') == 1 and preset.get('newGatherPriority') == 1 and preset.get('newSortOrder') == 1,
                {k: preset.get(k) for k in ('name', 'newMix', 'newGatherPriority', 'newSortOrder')})
        return {'file': path.name, 'bytes': path.stat().st_size, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                'notes': notes, 'cards': cards, 'media_files': len(media)}


def main():
    r = Report()
    notes = json.loads((BUILD / 'notes.json').read_text(encoding='utf-8'))
    manifest = {(m['entry_id'], m['role']): m for m in json.loads((ROOT / 'data/media-manifest.json').read_text(encoding='utf-8'))}
    entries = load_entries(require_examples=True)
    # --- counts and identities
    r.check('1,500 notes', len(notes) == 1500, len(notes))
    r.check('unique entry IDs', len({n['id'] for n in notes}) == len(notes))
    r.check('positions 1..1500 in order', [n['position'] for n in notes] == list(range(1, 1501)))
    targets = collections.Counter(n['thai'] for n in notes)
    homographs = {t for t, c in targets.items() if c > 1}
    homograph_ids = sorted(n['id'] for n in notes if n['thai'] in homographs)
    r.check('no duplicate targets except labelled homographs',
            all(sum(1 for n in notes if n['thai'] == t and '#' not in n['id']) == 1 for t in homographs),
            homograph_ids)
    meanings = {}
    for n in notes:
        if n['thai'] in homographs:
            meanings.setdefault(n['thai'], set()).add(n['meaning'])
    r.check('homographs have distinct meanings', all(len(v) == targets[k] for k, v in meanings.items()))
    r.check('ids differ from alphabet deck', not ({DECK_ID, MODEL_ID, CONFIG_ID} & ALPHABET_IDS))
    # --- fields
    empty = []
    for n in notes:
        values = dict(zip(FIELDS, fields(n)))
        missing = [f for f in REQUIRED if not values[f].strip()]
        if missing:
            empty.append((n['id'], missing))
    r.check('no empty required fields', not empty, empty[:10])
    no_hl = [n['id'] for n in notes if '<b class="hl">' not in n['sentence_html']]
    r.check('target highlighted in every sentence', not no_hl, no_hl[:10])
    stripped = [n['id'] for n in notes if re.sub(r'<[^>]+>', '', n['sentence_html']) != n['sentence']]
    r.check('highlighted sentence text equals sentence', not stripped, stripped[:10])
    # --- vocabulary rule
    results = analyse(entries, load_allowlist())
    summary = summarise(results)
    errors = [(x['position'], x['id'], x['errors']) for x in results if x['errors']]
    r.check('example checker: no errors', not errors, errors[:10])
    r.check('>= 90% of post-introduction examples introduce only the target', summary['only_target_rate'] >= 0.9, summary)
    exceptions = [{'position': x['position'], 'id': x['id'], 'later': x['later'], 'extras': x['extras']}
                  for x in results if x['later'] or x['extras']]
    # --- pronunciation
    bad_pron = [n['id'] for n in notes if not (n['paiboon'] and n['rtgs'] and n['ipa'])]
    r.check('Paiboon, RTGS and IPA for every headword', not bad_pron, bad_pron[:10])
    count_mismatch = [n['id'] for n in notes if len(n['syllables']) != len(re.split(r'[-\s]+', n['paiboon'].strip()))
                      or any(s['tone'] is None for s in n['syllables'])]
    r.check('tone count equals syllable count', not count_mismatch, count_mismatch[:10])
    unexplained = [n['id'] for n in notes for s in n['syllables'] if s.get('regular') is None]
    irregular = [(n['id'], s['thai'], s['tone']) for n in notes for s in n['syllables'] if s.get('regular') is False]
    r.check('every syllable tone explained by the spelling rules or flagged irregular', not unexplained, unexplained[:10])
    syllables = sum(len(n['syllables']) for n in notes)
    # --- audio
    files = {}
    label_errors, text_errors, checksum_errors = [], [], []
    for n in notes:
        for role in ('word', 'sentence'):
            ref = n[f'{role}_audio']
            m = manifest.get((n['id'], role))
            if not m or m['filename'] != ref['filename']:
                label_errors.append((n['id'], role, 'manifest mismatch'))
                continue
            label = n[f'{role}_audio_label_plain']
            if (m['type'] == 'human') != label.startswith('Human recording'):
                label_errors.append((n['id'], role, label))
            if m['type'] == 'synthetic' and 'Synthetic voice' not in label:
                label_errors.append((n['id'], role, label))
            spoken = n['thai'] if role == 'word' else n['sentence']
            if normal(m['spoken_text']) != normal(spoken):
                text_errors.append((n['id'], role, m['spoken_text']))
            if m['type'] == 'human' and normal(m['source_text']) != normal(spoken):
                text_errors.append((n['id'], role, 'source text ' + m['source_text']))
            if m['type'] == 'synthetic' and not m.get('voice', '').startswith('th-TH-'):
                label_errors.append((n['id'], role, 'non-Thai voice'))
            files[m['filename']] = m
    missing = [f for f in files if not (MEDIA / f).is_file()]
    r.check('every audio reference resolves to a file', not missing, missing[:10])
    for name, m in files.items():
        if (MEDIA / name).is_file() and hashlib.sha256((MEDIA / name).read_bytes()).hexdigest() != m['sha256']:
            checksum_errors.append(name)
    r.check('audio checksums match manifest', not checksum_errors, checksum_errors[:10])
    r.check('human/synthetic labels agree with manifest; Thai voices only', not label_errors, label_errors[:10])
    r.check('audio text matches the card (human clips exact)', not text_errors, text_errors[:10])
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        decoded = list(pool.map(decode, [MEDIA / f for f in files if (MEDIA / f).is_file()]))
    bad_decode = [d[0] for d in decoded if not d[1]]
    bad_duration = [(d[0], d[2]) for d in decoded if not 0.2 <= d[2] <= 20]
    r.check('every distinct audio file decodes completely (ffmpeg)', not bad_decode, bad_decode[:10])
    r.check('audio durations plausible (0.2-20 s)', not bad_duration, bad_duration[:10])
    # --- packages
    packages = {'full': inspect_apkg(BUILD / FULL, 1500, r, 'full'), 'pilot': inspect_apkg(BUILD / PILOT, 30, r, 'pilot')}
    audio_counts = collections.Counter(f'{role}_{n[role + "_audio"]["type"]}' for n in notes for role in ('word', 'sentence'))
    providers = collections.Counter(f'{role}: {n[role + "_audio"]["provider"]}' for n in notes for role in ('word', 'sentence'))
    report = {
        'ok': not r.failures, 'failures': r.failures, 'checks': r.checks,
        'counts': {'notes': len(notes), 'syllables': syllables, 'irregular_syllables': irregular,
                   'read_as_words': sum(1 for n in notes if n['read_as']), 'homograph_ids': homograph_ids,
                   'distinct_audio_files': len(files), 'audio_references': dict(sorted(audio_counts.items())),
                   'audio_providers': dict(sorted(providers.items()))},
        'vocabulary_rule': summary, 'vocabulary_exceptions': exceptions, 'packages': packages}
    (BUILD / 'validation-report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    for name, c in r.checks.items():
        print(('PASS ' if c['ok'] else 'FAIL ') + name + ('' if c['ok'] else f'  {c.get("detail")}'))
    print(json.dumps({'ok': report['ok'], **report['counts'], 'vocabulary_rule': summary}, ensure_ascii=False)[:1500])
    sys.exit(0 if report['ok'] else 1)


if __name__ == '__main__':
    main()
