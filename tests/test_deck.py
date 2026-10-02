"""Unit and data tests for the Thai From Zero 1.5K pipeline."""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'scripts'))

from check_entries import analyse, summarise  # noqa: E402
from th15k.data import join_tokens, load_allowlist, load_entries, load_wordlist  # noqa: E402
from th15k.pronounce import analyse_syllable, pronunciation, rule_tone, sentence_roman  # noqa: E402
from th15k.render import render  # noqa: E402
from th15k.templates import BACK, CSS, FIELDS, FRONT  # noqa: E402


@pytest.fixture(scope='module')
def entries():
    return load_entries(require_examples=True)


# Independently specified tones (Wiktionary/Thai textbook values) for regular and tricky words.
@pytest.mark.parametrize('word,tones', [
    ('กิน', ['mid']), ('ขอบคุณ', ['low', 'mid']), ('ผู้หญิง', ['falling', 'rising']),
    ('หนังสือ', ['rising', 'rising']), ('ครับ', ['high']), ('ค่ะ', ['falling']), ('คะ', ['high']),
    ('สวัสดี', ['low', 'low', 'mid']), ('อยู่', ['low']), ('น้ำ', ['high']), ('ห้องน้ำ', ['falling', 'high']),
    ('ทราบ', ['falling']), ('จริง', ['mid']), ('ก็', ['falling']), ('ไม่', ['falling']), ('ไม้', ['high']),
    ('ข้าว', ['falling']), ('ข่าว', ['low']), ('ขาว', ['rising']), ('มหาวิทยาลัย', ['high', 'rising', 'high', 'high', 'mid', 'mid']),
    ('อร่อย', ['low', 'low']), ('ภาษา', ['mid', 'rising']), ('เพราะ', ['high']), ('สบาย', ['low', 'mid']),
])
def test_known_tones(word, tones):
    assert [s['tone'] for s in pronunciation(word)['syllables']] == tones


@pytest.mark.parametrize('klass,live,long,mark,tone', [
    ('mid', True, True, '', 'mid'), ('high', True, True, '', 'rising'), ('low', True, True, '', 'mid'),
    ('mid', False, False, '', 'low'), ('high', False, True, '', 'low'), ('low', False, False, '', 'high'),
    ('low', False, True, '', 'falling'), ('mid', True, True, '่', 'low'), ('low', True, True, '่', 'falling'),
    ('mid', True, True, '้', 'falling'), ('high', True, True, '้', 'falling'), ('low', True, True, '้', 'high'),
    ('mid', True, True, '๊', 'high'), ('mid', True, True, '๋', 'rising'),
])
def test_rule_table(klass, live, long, mark, tone):
    assert rule_tone(klass, live, long, mark) == tone


def test_leading_letters_and_clusters():
    assert analyse_syllable('หมา')['class'] == 'high' and analyse_syllable('หมา')['tone'] == 'rising'
    assert analyse_syllable('อยู่')['class'] == 'mid' and analyse_syllable('อยู่')['tone'] == 'low'
    assert analyse_syllable('ครับ')['onset'] == 'คร' and analyse_syllable('ครับ')['tone'] == 'high'
    assert analyse_syllable('ขวด')['vowel'] == 'ua'  # ว is the vowel here, not a cluster
    assert analyse_syllable('กล้วย')['onset'] == 'กล'


def test_irregular_spellings_are_read_as():
    assert pronunciation('ทราบ')['respelling'] == 'ซาบ'
    assert pronunciation('จริง')['respelling'] == 'จิง'
    assert pronunciation('สวัสดี')['respelling'] == 'สะ-หวัด-ดี'
    assert not pronunciation('กิน')['read_differently']
    assert 'mái' in pronunciation('ไหม')['alternates']


def test_every_headword_has_pronunciation_and_rules():
    for e in load_wordlist():
        p = pronunciation(e.thai)
        assert p['paiboon'] and p['rtgs'] and p['ipa'], e.id
        assert len(p['syllables']) == len(re.split(r'[-\s]+', p['paiboon'])), e.id
        assert all(s['regular'] is not None for s in p['syllables']), e.id


def test_curriculum_shape(entries):
    assert len(entries) == 1500
    assert len({e.id for e in entries}) == 1500
    assert [e.id for e in entries[:4]] == ['สวัสดี', 'ครับ', 'ค่ะ', 'ขอบคุณ']
    senses = {e.id for e in entries if '#' in e.id}
    assert senses == {'ผม#hair', 'ที่#which', 'คืน#return', 'ใต้#south', 'ถูก#passive'}
    for e in entries:
        assert e.tokens and e.translation, e.id
        assert join_tokens(e.tokens) == e.sentence


def test_vocabulary_rule(entries):
    results = analyse(entries, load_allowlist())
    assert not [r for r in results if r['errors']]
    summary = summarise(results)
    assert summary['only_target_rate'] >= 0.9
    assert summary['post_intro_examples'] == 1400


def test_sentence_romanisation_alignment():
    allow = load_allowlist()
    roman = sentence_roman(['ผม', 'อยาก', 'กิน', 'ข้าว', 'ครับ'], allow, lambda t: pronunciation(t)['paiboon'])
    assert roman == 'pǒm yàak gin kâao kráp'
    assert sentence_roman(['ช้า', 'ๆ'], allow, lambda t: pronunciation(t)['paiboon']) == 'cháa cháa'


def test_templates_front_hides_answer_and_audio():
    values = {f: f'<{f}>' for f in FIELDS}
    values.update(WordAudio='[sound:w.mp3]', SentenceAudio='[sound:s.mp3]')
    front = render(FRONT, values, browser_audio=False)
    back = render(BACK, values, browser_audio=False)
    assert '[sound:' not in front and '<Meaning>' not in front and 'id="answer"' not in front
    assert back.index('[sound:w.mp3]') < back.index('[sound:s.mp3]')
    assert 'id="answer"' in back and '<Meaning>' in back
    assert '<details class="roman">' in front and '<details class="roman">' in back
    assert 'https://' not in CSS and '@import' not in CSS
    assert '.nightMode' in CSS


def test_identities_are_new():
    import deck
    assert {deck.DECK_ID, deck.MODEL_ID, deck.CONFIG_ID}.isdisjoint({1930710621, 1930710622, 1930710623})
    import genanki
    assert genanki.guid_for(deck.GUID_NAMESPACE, 'กิน') == genanki.guid_for(deck.GUID_NAMESPACE, 'กิน')
