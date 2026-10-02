"""Assemble one complete record per vocabulary entry (the single input of every output)."""
from __future__ import annotations

import csv
import html
import json
import re
from pathlib import Path

from th15k.data import DATA, SPECIAL, base, join_tokens, load_allowlist, load_entries
from th15k.pronounce import pronunciation, sentence_roman

MANIFEST = DATA / 'media-manifest.json'
CANDIDATES = DATA / 'candidates.tsv'
STAGES = [(1, 100, 'Introduction'), (101, 500, 'Everyday comprehension'), (501, 1500, 'Broader recognition')]
CONTOURS = {'mid': 'M6 15 L50 15', 'low': 'M6 19 Q28 24 50 25', 'falling': 'M6 7 Q24 3 50 25',
            'high': 'M6 13 Q32 12 50 4', 'rising': 'M6 20 Q30 31 50 6'}


def e(text) -> str:
    return html.escape(str(text), quote=True)


def contour(tone: str) -> str:
    return ('<svg class="contour" viewBox="0 0 56 30" aria-hidden="true" focusable="false">'
            '<path d="M4 5H52M4 25H52" class="guide"/>'
            f'<path d="{CONTOURS[tone]}" class="line"/></svg>')


def stage(position: int) -> str:
    return next(name for lo, hi, name in STAGES if lo <= position <= hi)


def load_manifest() -> dict:
    if not MANIFEST.exists():
        return {}
    return {(m['entry_id'], m['role']): m for m in json.loads(MANIFEST.read_text(encoding='utf-8'))}


def load_candidates() -> dict:
    with CANDIDATES.open(encoding='utf-8') as handle:
        return {row['thai']: row for row in csv.DictReader(handle, delimiter='\t')}


def audio_label(record: dict | None) -> tuple[str, str]:
    """(HTML label, plain label) for a manifest record."""
    if not record:
        return '', ''
    if record['type'] == 'human':
        who = record['provider']
        if record['provider'] == 'Tatoeba':
            who = f'Tatoeba · {record["speaker"]}'
        elif record['provider'].startswith('Lingua Libre'):
            who = f'Lingua Libre · {record["speaker"]}'
        link = f'<a href="{e(record["source_url"])}">{e(who)}</a>' if record.get('source_url') else e(who)
        return f'<span class="kind">Human recording</span> {link}', f'Human recording · {who}'
    voice = record['voice'].replace('th-TH-', '').replace('Neural', '')
    gender = 'female' if 'Premwadee' in voice else 'male'
    return (f'<span class="kind">Synthetic voice</span> Edge TTS {e(voice)} ({gender})',
            f'Synthetic voice · Edge TTS {voice} ({gender})')


def build_notes(require_audio: bool = True) -> list[dict]:
    entries = load_entries(require_examples=True)
    allow = load_allowlist()
    manifest = load_manifest()
    candidates = load_candidates()
    by_id = {x.id: x for x in entries}
    first = {}
    for x in entries:
        first.setdefault(x.thai, x)
    pron_cache: dict[str, dict] = {}

    def pron(word: str) -> dict:
        if word not in pron_cache:
            pron_cache[word] = pronunciation(word)
        return pron_cache[word]

    def ref(token: str):
        return by_id.get(token) or first.get(base(token))

    notes = []
    for x in entries:
        p = pron(x.thai)
        tokens = x.tokens
        targets = {i for i, t in enumerate(tokens) if t == x.id or ('#' not in x.id and '#' not in t and t == x.thai)}
        # Sentence HTML: target bold+underlined, <wbr> at word boundaries for clean line breaks.
        parts = []
        for i, t in enumerate(tokens):
            text = ' ' if t == '_' else base(t)
            piece = f'<b class="hl">{e(text)}</b>' if i in targets else e(text)
            parts.append(piece)
        sentence_html = '<wbr>'.join(parts)
        roman = sentence_roman(tokens, allow, lambda t: pron(base(t))['paiboon'])
        # Word by word: each token with its deck gloss.
        rows, new_here = [], []
        for t in tokens:
            if t in ('_', '?', '!', ','):
                continue
            if t == 'ๆ':
                rows.append('<li><span class="thai">ๆ</span> <span class="wb-roman"></span> <span class="wb-gloss">(say the word before it again)</span></li>')
                continue
            if t in allow:
                rows.append(f'<li><span class="thai">{e(t)}</span> <span class="wb-roman">{e(allow[t]["paiboon"])}</span> '
                            f'<span class="wb-gloss">{e(allow[t]["gloss"])}</span></li>')
                continue
            r = ref(t)
            if r is None:
                gloss = x.extras.get(base(t), '')
                rows.append(f'<li><span class="thai">{e(base(t))}</span> <span class="wb-gloss">{e(gloss)}</span></li>')
                new_here.append(f'{base(t)} “{gloss}”')
                continue
            cls = ' class="wb-target"' if r.id == x.id else ''
            rows.append(f'<li{cls}><span class="thai">{e(r.thai)}</span> <span class="wb-roman">{e(pron(r.thai)["paiboon"])}</span> '
                        f'<span class="wb-gloss">{e(r.gloss)}</span></li>')
            if r.position > x.position:
                new_here.append(f'{r.thai} “{r.gloss}” (card {r.position})')
        word_by_word = '<ul class="wordlist">' + ''.join(rows) + '</ul>'
        # Tone chips and rules.
        chips, rules = [], []
        for s in p['syllables']:
            klass = {'mid': 'middle class', 'high': 'high class', 'low': 'low class'}.get(s.get('klass'), '')
            if s.get('rule', '').startswith('Leading'):
                klass += ' (leading)'
            chips.append(f'<span class="syl" title="{e(s["roman"])}"><span class="syl-thai thai">{e(s["thai"])}</span>'
                         f'<span class="syl-tone">{contour(s["tone"])}{e(s["tone"])}</span>'
                         f'<span class="syl-class">{e(klass)}</span></span>')
            if s['rule']:
                verdict = '' if s['regular'] else ' Irregular: the dictionary tone is ' + s['tone'] + '.'
                rules.append(f'<li><span class="thai">{e(s["thai"])}</span> {e(s["rule"])}{e(verdict)}</li>')
        read_as = ''
        if p['read_differently']:
            read_as = p['respelling']
        tone_rules = ''
        if read_as:
            tone_rules += (f'<p>Written <span class="thai">{e(x.thai)}</span>, read as '
                           f'<span class="thai">{e(read_as)}</span>. The rules apply to the sounds:</p>')
        tone_rules += '<ul class="rules">' + ''.join(rules) + '</ul>'
        # Compound parts already introduced.
        compound = ''
        earlier = {y.thai: y for y in entries[:x.position - 1]}
        split, i = [], 0
        while i < len(x.thai):
            for j in range(len(x.thai), i, -1):
                piece = x.thai[i:j]
                if piece in earlier and piece != x.thai:
                    split.append(earlier[piece])
                    i = j
                    break
            else:
                split = []
                break
        if len(split) >= 2:
            compound = ' + '.join(f'<span class="thai">{e(y.thai)}</span> {e(y.gloss)}' for y in split)
        notes_text = [x.note, x.sentence_note, p['note']]
        if new_here:
            notes_text.append('New in this example: ' + '; '.join(new_here) + '.')
        notes_html = ' '.join(e(n) for n in notes_text if n)
        word_audio = manifest.get((x.id, 'word'))
        sentence_audio = manifest.get((x.id, 'sentence'))
        if require_audio and not (word_audio and sentence_audio):
            raise ValueError(f'Missing audio for {x.position} {x.id}')
        if sentence_audio and sentence_audio['spoken_text'] != x.sentence:
            if require_audio:
                raise ValueError(f'Sentence audio text differs for {x.id}: rerun scripts/fetch_audio.py')
            sentence_audio = None
        word_label, word_label_plain = audio_label(word_audio)
        sentence_label, sentence_label_plain = audio_label(sentence_audio)
        cand = candidates.get(x.thai)
        if cand:
            ranks = [f'spoken #{cand["subtitle_rank"]}' if cand['subtitle_rank'] else '',
                     f'textbook #{cand["textbook_rank"]}' if cand['textbook_rank'] else '',
                     f'written #{cand["written_rank"]}' if cand['written_rank'] else '']
            frequency = f'Frequency rank {cand["rank"]} of 6,000 candidates (' + ', '.join(r for r in ranks if r) + ').'
        else:
            frequency = 'Outside the 6,000 ranked candidates; included as everyday vocabulary.'
        wiki = 'https://en.wiktionary.org/wiki/' + x.thai + '#Thai'
        if sentence_audio and sentence_audio['type'] == 'human' and sentence_audio['provider'] == 'Lingopolo':
            example_source = 'Lingopolo'
            example_credit = f'Example: <a href="{e(sentence_audio["source_url"])}">Lingopolo</a> (CC BY-NC-SA 4.0); translation ours'
        elif sentence_audio and sentence_audio['type'] == 'human' and sentence_audio['provider'] == 'Tatoeba':
            example_source = 'Tatoeba'
            example_credit = f'Example: <a href="{e(sentence_audio["source_url"])}">Tatoeba</a> (CC BY 2.0 FR); translation ours'
        else:
            example_source = 'authored'
            example_credit = 'Example written for this deck (CC BY-SA 4.0)'

        def audio_credit(name, record):
            if not record:
                return ''
            if record['type'] == 'synthetic':
                return f'{name} audio: synthetic, Microsoft Edge TTS {e(record["voice"])}'
            return f'{name} audio: {e(record["attribution"])} ({e(record["licence"])})'
        credits = '. '.join(filter(None, [
            f'Pronunciation: <a href="{e(wiki)}">Wiktionary</a> (CC BY-SA 4.0)'
            + (f', {e(p["source"].replace("Wiktionary, ", ""))}' if 'composed' in p['source'] else ''),
            example_credit, audio_credit('Word', word_audio), audio_credit('Sentence', sentence_audio)])) + '.'
        alternates = ', '.join(p['alternates'])
        notes.append({
            'id': x.id, 'position': x.position, 'thai': x.thai, 'pos': x.pos, 'pos_name': x.pos_name,
            'meaning': x.meaning, 'gloss': x.gloss, 'classifier': x.classifier, 'tags': x.tags,
            'stage': stage(x.position), 'paiboon': p['paiboon'], 'rtgs': p['rtgs'], 'ipa': p['ipa'],
            'read_as': read_as, 'alternates': alternates, 'syllables': p['syllables'],
            'pron_source': p['source'], 'tokens': tokens, 'sentence': x.sentence,
            'sentence_html': sentence_html, 'sentence_roman': roman, 'translation': x.translation,
            'word_by_word_html': word_by_word, 'syllables_html': ''.join(chips), 'tone_rules_html': tone_rules,
            'compound_html': compound, 'notes_html': notes_html, 'new_here': new_here,
            'word_audio': word_audio, 'sentence_audio': sentence_audio,
            'word_audio_label': word_label, 'sentence_audio_label': sentence_label,
            'word_audio_label_plain': word_label_plain, 'sentence_audio_label_plain': sentence_label_plain,
            'frequency': frequency, 'candidate_rank': int(cand['rank']) if cand else None,
            'credits_html': credits, 'example_file': x.example_file, 'example_source': example_source,
            'speaker': 'male' if {base(t) for t in tokens} & {'ผม', 'ครับ'} else
                       'female' if {base(t) for t in tokens} & {'ค่ะ', 'คะ', 'ดิฉัน'} else 'neutral'})
    return notes


def strip_tags(text: str) -> str:
    return re.sub(r'<[^>]+>', '', text)


__all__ = ['build_notes', 'strip_tags', 'join_tokens', 'SPECIAL']
