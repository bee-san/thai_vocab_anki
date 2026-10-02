"""Generate the human-readable deliverables from build/notes.json.

  build/Card_Preview.html    every card (front + answer), searchable, light/dark, answers on/off
  build/Pilot_Preview.html   the first 30 cards
  build/Start_Here.html      first-session guide, settings, grading, pacing
  docs/WORDS.md              all 1,500 entries in teaching order
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from deck import DECK_NAME, PRESET_NAME, FULL, PILOT, fields  # noqa: E402
from th15k.render import card_html  # noqa: E402
from th15k.templates import CSS  # noqa: E402

BUILD = ROOT / 'build'
DOCS = ROOT / 'docs'
e = lambda s: html.escape(str(s), quote=True)  # noqa: E731

PREVIEW_CSS = '''
body{margin:0;background:#e6e1d4;font:15px system-ui,sans-serif}
nav{position:sticky;top:0;z-index:5;background:#1f2b29;color:#fff;padding:10px 14px;display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center}
nav input[type=search]{padding:6px 8px;border-radius:6px;border:0;min-width:180px}
nav label{white-space:nowrap}
.pair{display:flex;flex-wrap:wrap;gap:14px;justify-content:center;padding:14px 8px;border-bottom:1px solid #cfc7b3}
.pair .card{width:100%;max-width:480px;border-radius:14px;box-shadow:0 1px 4px rgba(0,0,0,.15);overflow:hidden}
.side-label{font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:#56655f;padding:6px 18px 0}
.nightMode .side-label{color:#a9bbb3}
.hide-answers .answer-side{display:none}
[hidden]{display:none!important}
'''

PREVIEW_JS = '''
const q=document.querySelector('#q'),night=document.querySelector('#night'),ans=document.querySelector('#answers');
const pairs=[...document.querySelectorAll('.pair')];
q.addEventListener('input',()=>{const v=q.value.trim().toLowerCase();let n=0;
 pairs.forEach(p=>{const hit=!v||p.dataset.search.includes(v);p.hidden=!hit;if(hit)n++;});
 document.querySelector('#count').textContent=n;});
night.addEventListener('change',()=>document.querySelectorAll('.card').forEach(c=>c.classList.toggle('nightMode',night.checked)));
ans.addEventListener('change',()=>document.body.classList.toggle('hide-answers',!ans.checked));
'''


def preview(notes: list[dict], output: Path, title: str):
    blocks = []
    strip_script = lambda s: re.sub(r'<script>.*?</script>', '', s, flags=re.S)  # noqa: E731
    for n in notes:
        values = fields(n)
        search = ' '.join([n['id'], n['thai'], n['meaning'], n['paiboon'], n['rtgs'], n['sentence'], n['translation'],
                           str(n['position'])]).lower()
        blocks.append(
            f'<section class="pair" id="card-{e(n["id"])}" data-search="{e(search)}">'
            f'<div class="card front-side"><div class="side-label">Front</div>{strip_script(card_html(values, "front"))}</div>'
            f'<div class="card answer-side"><div class="side-label">Answer</div>{strip_script(card_html(values, "back"))}</div></section>')
    page = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{e(title)}</title><style>{CSS}{PREVIEW_CSS}</style></head><body>'
            f'<nav><strong>{e(title)}</strong><input id="q" type="search" placeholder="Search Thai, English, romanisation" aria-label="Search cards">'
            f'<span><span id="count">{len(notes)}</span> cards</span>'
            f'<label><input type="checkbox" id="answers" checked> Show answers</label>'
            f'<label><input type="checkbox" id="night"> Dark mode</label></nav>'
            + ''.join(blocks) + f'<script>{PREVIEW_JS}</script></body></html>')
    output.write_text(page, encoding='utf-8')


def guide(notes: list[dict], summary: dict) -> str:
    audio = summary['audio_references']
    first = notes[:3]
    rows = ''.join(f'<li><span class="thai">{e(n["thai"])}</span> {e(n["meaning"])}</li>' for n in first)
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Start here · Thai From Zero 1.5K</title><style>
@font-face{{font-family:"TH15K Looped";src:url("_NotoSansThaiLooped-Regular.ttf")}}
body{{margin:0;background:#fbf8f1;color:#1f2b29;font:17px/1.6 system-ui,sans-serif}}
main{{max-width:720px;margin:auto;padding:24px 18px 48px;box-sizing:border-box}}
h1{{color:#1d6f63;line-height:1.2}}h2{{color:#1d6f63;margin-top:1.8em;font-size:1.25em}}
.thai{{font-family:"TH15K Looped",sans-serif;font-size:1.25em}}
table{{border-collapse:collapse;width:100%;font-size:15px}}td,th{{border-bottom:1px solid #ddd5c3;padding:6px 4px;text-align:left;vertical-align:top}}
.box{{background:#f2ede1;border-radius:12px;padding:12px 16px}}code{{background:#f2ede1;padding:1px 4px;border-radius:4px;overflow-wrap:anywhere}}
</style></head><body><main>
<h1>Start here: Thai From Zero 1.5K</h1>
<p>1,500 everyday Thai words in teaching order. Each card shows one word inside a short sentence made from words you have already met, with native or clearly labelled synthetic audio, tones, and romanisation on request.</p>
<p class="box"><strong>Do the alphabet deck first.</strong> This deck assumes you can sound out Thai syllables and know consonant classes, live and dead syllables, and tone marks from the owner's <em>Thai From Zero</em> reading deck. Romanisation is there as a safety net, not as the main way to read.</p>

<h2>1. Import and settings</h2>
<ol>
<li>Import <code>{e(FULL)}</code> (or try <code>{e(PILOT)}</code>, the first 30 cards, first).</li>
<li>Keep "Import deck presets" switched on. The deck gets its own preset, <strong>{e(PRESET_NAME)}</strong>.</li>
<li>Check the deck options: <strong>3 new cards/day</strong>, <strong>maximum reviews 9999</strong>, new card gather order <strong>Ascending position</strong>, sort order <strong>Order gathered</strong>, and <strong>show new cards after reviews</strong>. Learning steps: 1m 10m.</li>
<li>FSRS is a global choice in Anki; if you use it, 90% desired retention is a sensible start.</li>
</ol>
<p>Upgrading from the pilot: import the full package into the same profile. Notes keep their identity, so your pilot reviews stay and the remaining 1,470 cards are added. Do not delete the pilot cards first.</p>

<h2>2. Your first session</h2>
<p>The first three cards are:</p><ul>{rows}</ul>
<ol>
<li><strong>Front:</strong> read the big word and the sentence. The word is bold and underlined in the sentence. Ask yourself: <em>what does this mean here?</em></li>
<li>Stuck on the sound? Tap <strong>Romanisation</strong>. It shows Paiboon-style romanisation (tones and vowel length marked) and RTGS, the official system on road signs. The deck remembers whether you left it open.</li>
<li><strong>Reveal.</strong> The meaning comes first. The word recording plays, then the sentence. Listen, then say both once.</li>
<li><strong>Grade:</strong> <em>Again</em> if you did not know the meaning, <em>Good</em> if you did. Synonyms count. You are not graded on translating the whole sentence or on the tone details.</li>
</ol>

<h2>3. Reading the answer</h2>
<table>
<tr><th>Part</th><th>What it tells you</th></tr>
<tr><td>Meaning, part of speech, classifier</td><td>The primary meaning on this card. Countable nouns show their classifier: <span class="thai">หนังสือ</span> → <span class="thai">เล่ม</span>.</td></tr>
<tr><td>Word / Sentence audio</td><td>Labelled <em>Human recording</em> (Lingopolo, Tatoeba, Lingua Libre or Commons, linked to the source) or <em>Synthetic voice</em> (Microsoft Edge text-to-speech, Thai voices Premwadee and Niwat).</td></tr>
<tr><td>Read as</td><td>Shown when a word is not said as written (<span class="thai">ทราบ</span> is read <span class="thai">ซาบ</span>; <span class="thai">สวัสดี</span> is read <span class="thai">สะ-หวัด-ดี</span>).</td></tr>
<tr><td>Syllable chips</td><td>Each syllable with its tone (name and pitch sketch) and the class of its initial consonant.</td></tr>
<tr><td>Spelling → tone</td><td>The alphabet-deck rule behind each tone: class + live/dead (+ vowel length) + tone mark.</td></tr>
<tr><td>Word by word</td><td>Every word of the sentence with its romanisation and meaning.</td></tr>
<tr><td>More</td><td>The word in a modern loopless font, IPA, other common pronunciations, frequency evidence and credits.</td></tr>
</table>

<h2>4. Tones and classes in one minute</h2>
<p>Thai has five tones: mid, low, falling, high, rising. A syllable's tone comes from its initial consonant's <strong>class</strong> (middle, high, low), whether it is <strong>live</strong> (long vowel, or ending in m n ng y w) or <strong>dead</strong> (short vowel, or ending in p t k), and its <strong>tone mark</strong>. With no mark: middle + live → mid; high + live → rising; low + live → mid; middle or high + dead → low; low + dead → high (short vowel) or falling (long vowel). Mai ek ◌่ gives low (middle/high) or falling (low); mai tho ◌้ gives falling (middle/high) or high (low).</p>
<p>Everyday speech softens some words: <span class="thai">ไหม</span> is usually <em>mái</em>, <span class="thai">เขา</span> <em>káo</em>, <span class="thai">ฉัน</span> <em>chán</em>. Cards show the dictionary form and list the common one under "Also heard".</p>

<h2>5. Pace</h2>
<p>At three new cards a day, all 1,500 words are introduced in about 500 study days. That is an introduction schedule, not a promise about review time. If reviews take longer than you want, set new cards to 0 for a few days; if they feel easy, raise new cards to 5. Reviews always come first.</p>

<h2>6. What is in the deck</h2>
<ul>
<li>{summary["notes"]} notes, one recognition card each, in three stages: 1–100 introduction, 101–500 everyday comprehension, 501–1,500 broader recognition.</li>
<li>Word audio: {audio.get("word_human", 0)} human recordings, {audio.get("word_synthetic", 0)} synthetic. Sentence audio: {audio.get("sentence_human", 0)} human, {audio.get("sentence_synthetic", 0)} synthetic.</li>
<li>After card 100, every example sentence uses only the new word plus words from earlier cards.</li>
<li>To show romanisation permanently, add this line to the note type's Styling: <code>.roman-always{{display:block}} details.roman{{display:none}}</code></li>
</ul>
<p>Credits and licences: see SOURCES.md in the repository. Personal, non-commercial study only (some recordings are CC BY-NC-SA). Native-speaker proofreading is still pending; if something sounds wrong, trust the recording over the text and note it.</p>
</main></body></html>'''


def words_md(notes: list[dict]) -> str:
    lines = ['# All 1,500 words', '',
             'In actual teaching order (card position = new-card order). Romanisation is Paiboon-style; '
             'read the Thai first. Audio: H = human recording, S = synthetic voice (word / sentence).', '']
    stage = None
    for n in notes:
        if n['stage'] != stage:
            stage = n['stage']
            lo, hi = {'Introduction': (1, 100), 'Everyday comprehension': (101, 500), 'Broader recognition': (501, 1500)}[stage]
            lines += ['', f'## {lo}–{hi}: {stage}', '', '| # | Thai | Romanisation | Meaning | Example | Audio |',
                      '| ---: | --- | --- | --- | --- | --- |']
        audio = ('H' if n['word_audio']['type'] == 'human' else 'S') + '/' + ('H' if n['sentence_audio']['type'] == 'human' else 'S')
        cell = lambda s: str(s).replace('|', '\\|')  # noqa: E731
        lines.append(f'| {n["position"]} | {cell(n["thai"])} | {cell(n["paiboon"])} | {cell(n["meaning"])} | '
                     f'{cell(n["sentence"])} — {cell(n["translation"])} | {audio} |')
    return '\n'.join(lines) + '\n'


def main():
    notes = json.loads((BUILD / 'notes.json').read_text(encoding='utf-8'))
    summary = json.loads((BUILD / 'build-summary.json').read_text(encoding='utf-8'))
    preview(notes, BUILD / 'Card_Preview.html', f'{DECK_NAME} · all 1,500 cards')
    preview(notes[:30], BUILD / 'Pilot_Preview.html', f'{DECK_NAME} · pilot (30 cards)')
    (BUILD / 'Start_Here.html').write_text(guide(notes, summary), encoding='utf-8')
    DOCS.mkdir(exist_ok=True)
    (DOCS / 'WORDS.md').write_text(words_md(notes), encoding='utf-8')
    print('wrote previews, guide, docs/WORDS.md')


if __name__ == '__main__':
    main()
