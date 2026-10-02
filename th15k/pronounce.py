"""Pronunciation data for entries and example sentences.

Source of truth: Wiktionary (kaikki.org extract) Paiboon, Royal Institute (RTGS), IPA
and phonemic respelling. Each kaikki entry lists its phonemic forms, Paiboon forms,
RTGS forms and IPA in the same order, so index i of each list describes one
pronunciation. We take the first pronunciation that is not a bound (combining) form.

Wiktionary's respelling writes every syllable regularly (ทราบ → ซาบ, สวัสดี → สะ-หฺวัด-ดี),
with ฺ marking clusters and leading consonants. `analyse_syllable` applies the ordinary
spelling rules (consonant class, live/dead, vowel length, tone mark) to one respelled
syllable; its tone is compared with the IPA tone, which wins when they disagree.
"""
from __future__ import annotations

import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

import yaml
from pythainlp.tokenize import syllable_tokenize

ROOT = Path(__file__).resolve().parents[1]
EXTRACT = ROOT / 'data' / 'sources' / 'wiktionary-deck.json'
OVERRIDES = ROOT / 'data' / 'pronunciation-overrides.yaml'

MID = set('กจฎฏดตบปอ')
HIGH = set('ขฃฉฐถผฝศษสห')
LOW = set('คฅฆงชซฌญฑฒณทธนพฟภมยรลวฬฮ')
SONORANT = set('งญนมยรลว')
MARKS = {'่': 'mai ek', '้': 'mai tho', '๊': 'mai tri', '๋': 'mai chattawa'}
PRE = set('เแโใไ')
FINAL_SOUND = {**{c: 'k' for c in 'กขคฆ'}, **{c: 't' for c in 'ดตถทธจชซฎฏฐฑฒศษส'},
               **{c: 'p' for c in 'บปพฟภ'}, 'ง': 'ng', **{c: 'n' for c in 'นณญรลฬ'},
               'ม': 'm', 'ย': 'y', 'ว': 'w'}
IPA_TONE = {'˧': 'mid', '˨˩': 'low', '˥˩': 'falling', '˦˥': 'high', '˩˩˦': 'rising'}
TONE_ORDER = ['mid', 'low', 'falling', 'high', 'rising']
PHINTHU = 'ฺ'
CLUSTERS = {'กร', 'กล', 'กว', 'ขร', 'ขล', 'ขว', 'คร', 'คล', 'คว', 'ตร', 'ปร', 'ปล', 'พร', 'พล', 'ผล',
            'ทร', 'ฟร', 'ฟล', 'บร', 'บล', 'ดร'}
VOWEL_SIGNS = set('ะัาำิีึืุู็อ')


def _second_starts(rest: str, pre: str) -> bool:
    """True when rest[0] (a consonant after the first one) is part of the onset.

    Onset + vowel sign (หมา, ครับ); a front vowel already seen (ไหม, ไกล, เพลง); onset +
    implicit o + final (หมด, ตรง); onset + ว as the vowel ua + final (หมวก, กล้วย).
    A lone ว + final after one consonant is the vowel itself (ขวด, ห่วง), never an onset.
    """
    if len(rest) < 1:
        return False
    if pre:
        return True
    if len(rest) < 2:
        return False
    if rest[1] in VOWEL_SIGNS:
        return True
    if rest[0] != 'ว' and len(rest) == 2 and consonant_class(rest[1]):
        return True
    return rest[1] == 'ว' and len(rest) == 3 and bool(consonant_class(rest[2]))
ONSET_SOUND = {**dict.fromkeys('ก', 'k'), **dict.fromkeys('ขฃคฅฆ', 'kh'), 'ง': 'ng', 'จ': 'j',
               **dict.fromkeys('ฉชฌ', 'ch'), **dict.fromkeys('ซศษส', 's'), **dict.fromkeys('ญย', 'y'),
               **dict.fromkeys('ฎด', 'd'), **dict.fromkeys('ฏต', 't'), **dict.fromkeys('ฐฑฒถทธ', 'th'),
               **dict.fromkeys('ณน', 'n'), 'บ': 'b', 'ป': 'p', **dict.fromkeys('ผพภ', 'ph'),
               **dict.fromkeys('ฝฟ', 'f'), 'ม': 'm', 'ร': 'r', **dict.fromkeys('ลฬ', 'l'), 'ว': 'w',
               **dict.fromkeys('หฮ', 'h'), 'อ': ''}
CORE = {'aa': 'a', 'ii': 'i', 'uu': 'u', 'uue': 'ue', 'ee': 'e', 'oo': 'o', 'ɔɔ': 'ɔ'}


def sounds(a: dict) -> tuple:
    """Comparable (onset sounds, vowel quality, final sound) of an analysed syllable."""
    onset = a['onset'][1:] if a['leading'] else a['onset']
    vowel, final = CORE.get(a['vowel'], a['vowel']), a['final']
    if vowel in ('am', 'ai', 'ao'):
        vowel, final = 'a', {'am': 'm', 'ai': 'y', 'ao': 'w'}[vowel]
    return (tuple(ONSET_SOUND.get(c, c) for c in onset), vowel, final)


def consonant_class(c: str) -> str | None:
    return 'mid' if c in MID else 'high' if c in HIGH else 'low' if c in LOW else None


def rule_tone(klass: str, live: bool, long: bool, mark: str) -> str:
    if mark == '่':
        return 'falling' if klass == 'low' else 'low'
    if mark == '้':
        return 'high' if klass == 'low' else 'falling'
    if mark == '๊':
        return 'high'
    if mark == '๋':
        return 'rising'
    if live:
        return 'rising' if klass == 'high' else 'mid'
    if klass == 'low':
        return 'falling' if long else 'high'
    return 'low'


def _vowel(pre: str, rest: str):
    """Return (vowel_label, long, glide_or_nasal, final_consonant) for the part after the onset."""
    def closed(sign_len: int, label: str, long: bool):
        tail = rest[sign_len:]
        return (label, long, False, tail[:1] if tail else '')
    if pre == '':
        if rest == 'ะ':
            return ('a', False, False, '')
        if rest.startswith('ัว'):
            return closed(2, 'ua', True)
        if rest.startswith('ั'):
            return closed(1, 'a', False)
        if rest.startswith('ำ'):
            return ('am', False, True, '')
        if rest.startswith('า'):
            return closed(1, 'aa', True)
        for sign, label, long in (('ิ', 'i', False), ('ี', 'ii', True), ('ึ', 'ue', False),
                                  ('ุ', 'u', False), ('ู', 'uu', True)):
            if rest.startswith(sign):
                return closed(1, label, long)
        if rest.startswith('ือ'):
            return closed(2, 'uue', True)
        if rest.startswith('ื'):
            return closed(1, 'uue', True)
        if rest.startswith('็อ'):
            return closed(2, 'ɔ', False)
        if rest.startswith('อ'):
            return closed(1, 'ɔɔ', True)
        if len(rest) >= 2 and rest[0] == 'ว':
            return closed(1, 'ua', True)
        if len(rest) == 1:
            return ('o', False, False, rest)
        if rest == '':
            return ('ɔɔ', True, False, '')
    if pre == 'เ':
        if rest == 'ะ':
            return ('e', False, False, '')
        if rest.startswith('็'):
            return closed(1, 'e', False)
        if rest.startswith('าะ'):
            return ('ɔ', False, False, '')
        if rest.startswith('า'):
            return ('ao', False, True, '')
        if rest.startswith('อะ'):
            return ('oe', False, False, '')
        if rest.startswith('อ'):
            return closed(1, 'oe', True)
        if rest.startswith('ิ'):
            return closed(1, 'oe', True)
        if rest.startswith('ียะ'):
            return ('ia', False, False, '')
        if rest.startswith('ีย'):
            return closed(2, 'ia', True)
        if rest.startswith('ือะ'):
            return ('uea', False, False, '')
        if rest.startswith('ือ'):
            return closed(2, 'uea', True)
        if rest == 'ย':
            return ('oe', True, True, 'ย')
        return ('ee', True, False, rest[:1])
    if pre == 'แ':
        if rest == 'ะ':
            return ('ae', False, False, '')
        if rest.startswith('็'):
            return closed(1, 'ae', False)
        return ('ae', True, False, rest[:1])
    if pre == 'โ':
        if rest == 'ะ':
            return ('o', False, False, '')
        return ('oo', True, False, rest[:1])
    if pre in ('ใ', 'ไ'):
        return ('ai', False, True, rest[:1] if rest[:1] == 'ย' else '')
    return None


def analyse_syllable(syllable: str, join_onset: bool = True) -> dict | None:
    """Analyse one regular (respelled or written) syllable. Returns None when it cannot be parsed.

    join_onset=False reads a second consonant as part of the rhyme (แห้ง = ห + แ-ง), the
    other reading of spellings such as เ/แ/โ + ห + sonorant.
    """
    s = unicodedata.normalize('NFC', syllable).replace('\u0304', '')
    s = re.sub(r'[\u0e01-\u0e2e]์', '', s)  # silent consonant + thanthakhat
    mark = next((m for m in MARKS if m in s), '')
    s = ''.join(ch for ch in s if ch not in MARKS)
    # Wiktionary writes ็ after a vowel sign (เงิ็น, เปิ็้น) to mark an unorthographic short vowel.
    force_short = bool(re.search('[ัิีึืุู]็', s))
    s = re.sub('([ัิีึืุู])็', r'\1', s)
    pre = s[0] if s and s[0] in PRE else ''
    body = s[1:] if pre else s
    if not body or consonant_class(body[0]) is None:
        return None
    c1 = body[0]
    onset, rest, leading = c1, body[1:], ''
    if rest.startswith(PHINTHU) and len(rest) > 1 and consonant_class(rest[1]):
        c2 = rest[1]
        onset, rest = c1 + c2, rest[2:]
        if c1 in 'หอ' and c2 in SONORANT:
            leading = c1
    elif join_onset and c1 == 'ห' and rest[:1] and rest[0] in SONORANT and _second_starts(rest, pre):
        onset, rest, leading = c1 + rest[0], rest[1:], 'ห'  # written leading ห: หมา, หนัง, หมด, ไหม
    elif join_onset and c1 == 'อ' and len(rest) > 1 and rest[0] == 'ย' and (rest[1] in VOWEL_SIGNS or pre):
        onset, rest, leading = 'อย', rest[1:], 'อ'  # อย่า อยู่ อย่าง อยาก
    elif join_onset and c1 + rest[:1] in CLUSTERS and _second_starts(rest, pre):
        onset, rest = c1 + rest[0], rest[1:]  # written clusters: ครับ, ปลา, เพลง, กว่า, ตรง, กล้วย
    vowel = _vowel(pre, rest)
    if vowel is None:
        return None
    label, long, glide, final = vowel
    if force_short:
        long = False
    final_sound = FINAL_SOUND.get(final, '') if final else ''
    if final and not final_sound:
        return None
    if final_sound in ('k', 't', 'p'):
        live = False
    elif final_sound:
        live = True
    else:
        live = long or glide
    klass = consonant_class(c1)
    tone = rule_tone(klass, live, long, mark)
    return {'onset': onset, 'leading': leading, 'class': klass, 'vowel': label, 'long': long,
            'final': final_sound, 'live': live, 'mark': mark, 'tone': tone}


def explain(a: dict) -> str:
    klass = {'mid': 'Middle', 'high': 'High', 'low': 'Low'}[a['class']]
    onset = a['onset']
    if a['leading'] == 'ห':
        who = f'Leading ห + {onset[1]}: high class'
    elif a['leading'] == 'อ':
        who = 'Leading อ + ย: middle class'
    elif len(onset) == 2:
        who = f'{onset} cluster: {klass.lower()} class (from {onset[0]})'
    else:
        who = f'{onset} {klass.lower()} class'
    if a['live']:
        kind = 'live'
    elif a['class'] == 'low' and not a['mark']:
        kind = 'dead, ' + ('long vowel' if a['long'] else 'short vowel')
    else:
        kind = 'dead'
    mark = f'{MARKS[a["mark"]]} ◌{a["mark"]}' if a['mark'] else 'no tone mark'
    return f'{who} + {kind} + {mark} → {a["tone"]}'


def ipa_tones(ipa: str) -> list[str | None]:
    syllables = [s for s in re.split(r'[.\s]', ipa.strip('/').strip('.')) if s]
    out = []
    for syllable in syllables:
        match = re.search(r'([˥˦˧˨˩]+)$', syllable)
        out.append(IPA_TONE.get(match.group(1)) if match else None)
    return out


def split_roman(text: str) -> list[str]:
    return [x for x in re.split(r'[-\s]+', text.strip()) if x]


@lru_cache(maxsize=1)
def extract() -> dict:
    return json.loads(EXTRACT.read_text(encoding='utf-8'))


@lru_cache(maxsize=1)
def overrides() -> dict:
    return yaml.safe_load(OVERRIDES.read_text(encoding='utf-8')) or {} if OVERRIDES.exists() else {}


def wiktionary_forms(word: str) -> list[dict]:
    """All pronunciations of a headword, in Wiktionary order, as aligned dicts."""
    forms = []
    for index, entry in enumerate(extract().get(word, [])):
        n = len(entry['paiboon'])
        for i in range(n):
            forms.append({'paiboon': entry['paiboon'][i],
                          'rtgs': entry['rtgs'][i] if i < len(entry['rtgs']) else '',
                          'ipa': entry['ipa'][i] if i < len(entry['ipa']) else '',
                          'respelling': entry['phonemic'][i] if i < len(entry['phonemic']) else word,
                          'tags': entry['phonemic_tags'][i] if i < len(entry['phonemic_tags']) else [],
                          'entry': index})
    unique, seen = [], set()
    for form in forms:
        key = (form['paiboon'], form['ipa'])
        if key not in seen:
            seen.add(key)
            unique.append(form)
    return unique


def display_thai(syllable: str) -> str:
    """Respelled syllable as shown to learners: no phinthu, no unorthographic ็."""
    s = syllable.replace(PHINTHU, '')
    s = re.sub('([ัิีึืุู])็', r'\1', s)
    return re.sub('็([่้๊๋])', r'\1', s)


def primary_form(word: str) -> dict | None:
    forms = [f for f in wiktionary_forms(word) if not f['paiboon'].endswith('-') and not f['ipa'].endswith('./')]
    if not forms:
        return None
    plain = [f for f in forms if not ({'colloquial', 'informal'} & set(f['tags']))]
    return (plain or forms)[0]


def compose(word: str) -> tuple[list[str], list[dict]] | None:
    """Split a word without its own Wiktionary entry into the longest Wiktionary headwords."""
    parts, i = [], 0
    while i < len(word):
        for j in range(len(word), i, -1):
            if primary_form(word[i:j]):
                parts.append(word[i:j])
                i = j
                break
        else:
            return None
    return parts, [primary_form(p) for p in parts]


def pronunciation(word: str) -> dict:
    """Full pronunciation record for a headword (plain spelling, no #sense)."""
    override = overrides().get(word, {})
    form = primary_form(word)
    source = 'Wiktionary'
    if form is None:
        composed = compose(word)
        if not composed:
            raise ValueError(f'No pronunciation for {word}')
        parts, forms = composed
        form = {'paiboon': '-'.join(f['paiboon'] for f in forms), 'rtgs': '-'.join(f['rtgs'] for f in forms),
                'ipa': '/' + '.'.join(f['ipa'].strip('/') for f in forms) + '/',
                'respelling': '-'.join(f['respelling'] for f in forms), 'tags': []}
        source = 'Wiktionary, composed from ' + ' + '.join(parts)
    form = {**form, **{k: v for k, v in override.items() if k in ('paiboon', 'rtgs', 'ipa', 'respelling')}}
    if override:
        source += '; override in data/pronunciation-overrides.yaml'
    respelled = split_roman(form['respelling'])
    romans = split_roman(form['paiboon'])
    tones = ipa_tones(form['ipa'])
    aligned = len(respelled) == len(romans) == len(tones)
    written = [s for s in syllable_tokenize(word, engine='dict') if s.strip()] if aligned else []
    use_written = len(written) == len(respelled)
    syllables, notes, irregular_spelling = [], [], not use_written
    for i, tone in enumerate(tones):
        info = {'thai': display_thai(respelled[i]) if aligned else '', 'roman': romans[i] if i < len(romans) else '',
                'tone': tone, 'written': False}
        ar = analyse_syllable(respelled[i]) if aligned else None
        chosen = ar
        matched = None
        if use_written and ar:
            for join in (True, False):
                aw = analyse_syllable(written[i], join)
                if aw and sounds(aw) == sounds(ar) and aw['tone'] == tone:
                    matched = aw
                    break
        if matched:
            chosen = matched
            info.update(thai=written[i], written=True)
            if matched['long'] != ar['long']:
                notes.append(f'{written[i]} is said with a {"long" if ar["long"] else "short"} vowel ({info["roman"]}).')
        elif use_written:
            irregular_spelling = True
        if chosen:
            info.update(rule_tone=chosen['tone'], regular=chosen['tone'] == tone, rule=explain(chosen),
                        klass=chosen['class'], live=chosen['live'], long=chosen['long'], mark=chosen['mark'])
        else:
            info.update(rule_tone=None, regular=None, rule='')
        syllables.append(info)
    primary_entry = form.get('entry')
    alternates = [f['paiboon'] for f in wiktionary_forms(word)
                  if f['paiboon'] != form['paiboon'] and not f['paiboon'].endswith('-')
                  and f.get('entry') == primary_entry and len(split_roman(f['paiboon'])) == len(romans)]
    read_as = '-'.join(display_thai(r) for r in respelled) if irregular_spelling else ''
    if read_as.replace('-', '') == word:
        read_as = ''
    note = ' '.join(filter(None, [override.get('note', '')] + notes))
    return {'paiboon': form['paiboon'], 'rtgs': form['rtgs'], 'ipa': form['ipa'],
            'respelling': read_as, 'read_differently': bool(read_as),
            'syllables': syllables, 'aligned': aligned, 'alternates': alternates, 'source': source,
            'note': note}


def sentence_roman(tokens: list[str], allow: dict, roman_of) -> str:
    """Paiboon romanisation of a tokenised sentence (token Paiboon joined by spaces)."""
    out: list[str] = []
    for token in tokens:
        if token == '_':
            if out:
                out[-1] += ','
            continue
        if token == 'ๆ':
            out.append(out[-1].rstrip(',') if out else '')
            continue
        if token in '?!,':
            if out:
                out[-1] += token
            continue
        out.append(allow[token]['paiboon'] if token in allow else roman_of(token))
    return ' '.join(out)
