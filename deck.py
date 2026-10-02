"""Build the Thai From Zero · 1.5K Anki packages from the curated data.

Outputs (build/, gitignored): Thai_From_Zero_1.5K.apkg (1,500 notes),
Thai_From_Zero_1.5K_Pilot.apkg (first 30), notes.json, build-summary.json and copies of
the packaged media for the HTML previews.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import html
import json
import shutil
import sys
from pathlib import Path

import genanki

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from th15k.notes import build_notes  # noqa: E402
from th15k.templates import BACK, CSS, FIELDS, FRONT  # noqa: E402

BUILD = ROOT / 'build'
MEDIA = ROOT / 'media'
FONTS = ['_NotoSansThaiLooped-Regular.ttf', '_NotoSansThai-Regular.ttf', '_NotoSans-Regular.ttf']
# New identities. The alphabet deck (bee-san/thai_anki) uses 1930710621-1930710623.
DECK_ID = 1938215001
MODEL_ID = 1938215002
CONFIG_ID = 1938215003
DECK_NAME = 'Thai From Zero 1.5K'
MODEL_NAME = 'Thai From Zero 1.5K · Vocabulary'
PRESET_NAME = 'Thai From Zero 1.5K · 3 a day'
GUID_NAMESPACE = 'thai-from-zero-1500-v1'
FULL = 'Thai_From_Zero_1.5K.apkg'
PILOT = 'Thai_From_Zero_1.5K_Pilot.apkg'
DESCRIPTION = ('A curated, frequency-informed beginner Thai vocabulary deck: 1,500 words in teaching order, '
               'each with a short example built from earlier words, word and sentence audio, tones and romanisation. '
               'Do the Thai From Zero reading deck first. Three new cards a day, reviews first. '
               'Personal, non-commercial study; see the Start Here guide and SOURCES.md for credits and licences.')


def esc(text: str) -> str:
    return html.escape(text or '', quote=False)


def model() -> genanki.Model:
    return genanki.Model(
        MODEL_ID, MODEL_NAME, fields=[{'name': f, 'font': 'Arial'} for f in FIELDS],
        templates=[{'name': 'Recognition', 'qfmt': FRONT, 'afmt': BACK}], css=CSS, sort_field_index=1)


def fields(n: dict) -> list[str]:
    values = {
        'ID': n['id'], 'Position': f'{n["position"]:04d}', 'Thai': esc(n['thai']), 'Meaning': esc(n['meaning']),
        'PartOfSpeech': esc(n['pos_name']), 'Classifier': esc(n['classifier'].replace('/', ' / ')),
        'Paiboon': esc(n['paiboon']), 'RTGS': esc(n['rtgs']), 'IPA': esc(n['ipa']), 'ReadAs': esc(n['read_as']),
        'OtherPronunciations': esc(n['alternates']), 'Syllables': n['syllables_html'],
        'ToneRules': n['tone_rules_html'], 'Compound': n['compound_html'], 'Sentence': n['sentence_html'],
        'SentenceRoman': esc(n['sentence_roman']), 'SentenceMeaning': esc(n['translation']),
        'WordByWord': n['word_by_word_html'], 'Notes': n['notes_html'],
        'WordAudio': f'[sound:{n["word_audio"]["filename"]}]', 'SentenceAudio': f'[sound:{n["sentence_audio"]["filename"]}]',
        'WordAudioInfo': n['word_audio_label'], 'SentenceAudioInfo': n['sentence_audio_label'],
        'Frequency': esc(n['frequency']), 'Stage': esc(n['stage']), 'Credits': n['credits_html'],
    }
    return [values[f] for f in FIELDS]


class StudyDeck(genanki.Deck):
    """Deck with its own options preset (three new cards a day, reviews first, ascending position)."""

    def to_json(self):
        return {**super().to_json(), 'conf': CONFIG_ID}

    def write_to_db(self, cursor, timestamp, id_gen):
        super().write_to_db(cursor, timestamp, id_gen)
        configs = json.loads(cursor.execute('SELECT dconf FROM col').fetchone()[0])
        config = json.loads(json.dumps(configs['1']))
        config.update(id=CONFIG_ID, name=PRESET_NAME, mod=int(timestamp), usn=-1,
                      newMix=1, newGatherPriority=1, newSortOrder=1, desiredRetention=0.9)
        config['new'].update(perDay=3, order=1, delays=[1.0, 10.0])
        config['rev']['perDay'] = 9999
        configs[str(CONFIG_ID)] = config
        cursor.execute('UPDATE col SET dconf = ?', (json.dumps(configs),))


def package(notes: list[dict], output: Path) -> dict:
    deck = StudyDeck(DECK_ID, DECK_NAME, description=DESCRIPTION)
    m = model()
    for n in notes:
        tags = ['th15k', f'stage::{n["stage"].lower().replace(" ", "-")}'] + [f'topic::{t}' for t in n['tags']]
        tags += [f'audio::word-{n["word_audio"]["type"]}', f'audio::sentence-{n["sentence_audio"]["type"]}']
        deck.add_note(genanki.Note(model=m, fields=fields(n), guid=genanki.guid_for(GUID_NAMESPACE, n['id']),
                                   tags=tags, due=n['position']))
    files = {n['word_audio']['filename'] for n in notes} | {n['sentence_audio']['filename'] for n in notes}
    pkg = genanki.Package(deck)
    pkg.media_files = [str(MEDIA / f) for f in sorted(files)] + [str(MEDIA / f) for f in FONTS]
    pkg.write_to_file(str(output))
    return {'file': output.name, 'notes': len(notes), 'media_files': len(pkg.media_files),
            'bytes': output.stat().st_size, 'sha256': hashlib.sha256(output.read_bytes()).hexdigest()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot-only', action='store_true')
    args = parser.parse_args()
    BUILD.mkdir(exist_ok=True)
    notes = build_notes(require_audio=True)
    if len(notes) != 1500:
        raise SystemExit(f'Expected 1,500 notes, got {len(notes)}')
    results = {'pilot': package(notes[:30], BUILD / PILOT)}
    if not args.pilot_only:
        results['full'] = package(notes, BUILD / FULL)
    for f in FONTS:
        shutil.copyfile(MEDIA / f, BUILD / f)
    for n in notes:
        for role in ('word_audio', 'sentence_audio'):
            shutil.copyfile(MEDIA / n[role]['filename'], BUILD / n[role]['filename'])
    (BUILD / 'notes.json').write_text(json.dumps(notes, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    audio = collections.Counter()
    for n in notes:
        audio[f'word_{n["word_audio"]["type"]}'] += 1
        audio[f'sentence_{n["sentence_audio"]["type"]}'] += 1
    summary = {'notes': len(notes), 'cards': len(notes), 'pilot_notes': 30, 'packages': results,
               'audio_references': dict(sorted(audio.items())),
               'distinct_audio_files': len({n[r]['filename'] for n in notes for r in ('word_audio', 'sentence_audio')}),
               'stages': dict(collections.Counter(n['stage'] for n in notes)),
               'ids': {'deck': DECK_ID, 'model': MODEL_ID, 'preset': CONFIG_ID}}
    (BUILD / 'build-summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
