"""Fetch, synthesise, process and audit word and sentence audio.

Policy (README §7): exact-text human recordings first (Lingopolo; then Lingua Libre or
Wiktionary-linked Commons files for words; CC BY 4.0 Tatoeba recordings for sentences),
otherwise Microsoft Edge TTS with a Thai voice: th-TH-NiwatNeural for male-speaker
sentences and male-only words, th-TH-PremwadeeNeural otherwise. Synthetic audio is
labelled as such.

Politeness: one connection to each site with a delay, timeouts and bounded retries;
everything is cached in .cache/audio so reruns download nothing new.

Output: media/th15k_*.mp3 (gitignored), data/media-manifest.json (committed),
data/missing-media.json.
"""
from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from th15k.data import MALE, base, load_entries  # noqa: E402

CACHE = ROOT / '.cache' / 'audio'
MEDIA = ROOT / 'media'
SOURCES = ROOT / 'data' / 'sources'
MANIFEST = ROOT / 'data' / 'media-manifest.json'
UA = {'User-Agent': 'ThaiVocabDeck/1.0 (personal study deck; github.com/bee-san; low-rate)'}
FEMALE_VOICE = 'th-TH-PremwadeeNeural'
MALE_VOICE = 'th-TH-NiwatNeural'
VOICE_INFO = {FEMALE_VOICE: 'Premwadee (female)', MALE_VOICE: 'Niwat (male)'}
MALE_WORDS = {'ผม', 'ครับ'}
TTS_LICENCE = 'Generated with Microsoft Edge online text-to-speech; Microsoft terms apply; personal non-commercial study use'
_last_request: dict[str, float] = {}


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def normal(text: str) -> str:
    return re.sub(r'[\s?!.,"“”\'’]+', '', text)


def polite_get(url: str, host_delay: float = 1.0) -> bytes:
    host = url.split('/')[2]
    for attempt in range(4):
        wait = host_delay - (time.time() - _last_request.get(host, 0))
        if wait > 0:
            time.sleep(wait)
        _last_request[host] = time.time()
        try:
            response = requests.get(url, headers=UA, timeout=40)
            if response.status_code == 404:
                raise FileNotFoundError(url)
            response.raise_for_status()
            if not response.content or response.content[:15].lower().startswith((b'<!doctype', b'<html')):
                raise ValueError('not an audio file: ' + url)
            return response.content
        except (requests.RequestException, ValueError):
            if attempt == 3:
                raise
            time.sleep(4 * (attempt + 1))
    raise RuntimeError(url)


def ffprobe(path: Path) -> dict:
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration,format_name:stream=codec_name,sample_rate,channels',
                          '-of', 'json', str(path)], capture_output=True, text=True, check=True)
    data = json.loads(out.stdout)
    stream = (data.get('streams') or [{}])[0]
    return {'duration': float(data['format']['duration']), 'codec': stream.get('codec_name'),
            'sample_rate': stream.get('sample_rate'), 'channels': stream.get('channels')}


def decode_ok(path: Path) -> bool:
    result = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 'null', '-'], capture_output=True, text=True)
    return result.returncode == 0 and not result.stderr.strip()


def process(raw: Path, dest: Path) -> dict:
    """Trim leading/trailing silence, normalise conservatively, encode mono MP3."""
    trim = ('silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse,'
            'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.12,areverse')
    probe = subprocess.run(['ffmpeg', '-v', 'info', '-i', str(raw), '-af', trim + ',volumedetect', '-f', 'null', '-'],
                           capture_output=True, text=True)
    mean = re.search(r'mean_volume: (-?[\d.]+) dB', probe.stderr)
    peak = re.search(r'max_volume: (-?[\d.]+) dB', probe.stderr)
    gain = 0.0
    if mean and peak:
        gain = min(-19.0 - float(mean.group(1)), -1.5 - float(peak.group(1)))
        gain = max(-12.0, min(gain, 18.0))
    tmp = dest.with_suffix('.tmp.mp3')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(raw), '-af', f'{trim},volume={gain:.2f}dB',
                    '-ac', '1', '-ar', '44100', '-c:a', 'libmp3lame', '-b:a', '64k', str(tmp)], check=True)
    info = ffprobe(tmp)
    if info['duration'] < 0.2:
        # Trimming was too aggressive (very quiet clip): keep the untrimmed audio.
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(raw), '-af', f'volume={gain:.2f}dB',
                        '-ac', '1', '-ar', '44100', '-c:a', 'libmp3lame', '-b:a', '64k', str(tmp)], check=True)
        info = ffprobe(tmp)
    tmp.rename(dest)
    return {'gain_db': round(gain, 2), 'trimmed': True, **info}


def file_name(role: str, key: str) -> str:
    return 'th15k_' + hashlib.sha256(f'{role}|{key}'.encode()).hexdigest()[:20] + '.mp3'


def load_sources():
    lingopolo = json.loads((SOURCES / 'lingopolo-index.json').read_text(encoding='utf-8'))['by_thai']
    lingo_norm: dict[str, list] = {}
    for thai, items in lingopolo.items():
        lingo_norm.setdefault(normal(thai), []).extend(items)
    tatoeba = json.loads((SOURCES / 'tatoeba-thai.json').read_text(encoding='utf-8'))
    tat_norm: dict[str, list] = {}
    for sid, item in tatoeba.items():
        for audio in item['audio']:
            if audio['licence'] == 'CC BY 4.0':
                tat_norm.setdefault(normal(item['thai']), []).append({'sid': sid, **audio, 'thai': item['thai']})
    lingualibre = json.loads((SOURCES / 'lingualibre-thai.json').read_text(encoding='utf-8'))
    wiki = json.loads((SOURCES / 'wiktionary-extract.json').read_text(encoding='utf-8'))
    return lingopolo, lingo_norm, tat_norm, lingualibre, wiki


def best_lingopolo(items: list, meaning: str) -> dict:
    words = set(re.findall(r'[a-z]+', meaning.lower()))
    def score(item):
        english = set(re.findall(r'[a-z]+', item['english'].lower()))
        speaker = 0 if '(' not in item['english'] else -0.1
        return (len(words & english) + speaker, -len(item['english']), item['entry_url'])
    return sorted(items, key=score, reverse=True)[0]


def commons_meta(title: str) -> dict:
    params = {'action': 'query', 'titles': title, 'prop': 'imageinfo', 'iiprop': 'url|extmetadata|user', 'format': 'json'}
    data = requests.get('https://commons.wikimedia.org/w/api.php', params=params, headers=UA, timeout=30).json()
    page = next(iter(data['query']['pages'].values()))
    info = page['imageinfo'][0]
    meta = info.get('extmetadata', {})
    strip = lambda s: re.sub('<[^>]+>', '', s or '').strip()
    return {'url': info['url'], 'page': info['descriptionurl'], 'user': info.get('user', ''),
            'licence': strip(meta.get('LicenseShortName', {}).get('value')),
            'artist': strip(meta.get('Artist', {}).get('value'))}


def native_thai(user: str) -> bool:
    """True when the uploader's Commons user page declares Thai as a native language (Babel th / th-N)."""
    cache = CACHE / 'speakers.json'
    known = json.loads(cache.read_text()) if cache.exists() else {}
    if user not in known:
        try:
            text = requests.get('https://commons.wikimedia.org/w/index.php', headers=UA, timeout=30,
                                params={'title': 'User:' + user, 'action': 'raw'}).text
        except requests.RequestException:
            text = ''
        codes = re.findall(r'(?<![\w-])(th(?:-[0-5N])?)(?![\w-])', ' '.join(re.findall(r'\{\{#?[Bb]abel[:|]([^}]*)\}\}', text)))
        known[user] = any(code in ('th', 'th-N') for code in codes)
        cache.write_text(json.dumps(known, ensure_ascii=False, indent=1))
    return known[user]


def human_word(entry, sources) -> dict | None:
    lingopolo, _, _, lingualibre, wiki = sources
    items = lingopolo.get(entry.thai)
    if items:
        item = best_lingopolo(items, entry.meaning)
        return {'type': 'human', 'provider': 'Lingopolo', 'source_url': item['entry_url'], 'audio_url': item['audio_url'],
                'source_text': item['thai'], 'source_english': item['english'], 'speaker': 'Lingopolo (speaker not named)',
                'licence': 'CC BY-NC-SA 4.0', 'attribution': f'Lingopolo, {item["entry_url"]}'}
    files = lingualibre.get(entry.thai)
    if files:
        title = files[0]['file']
        meta = commons_meta(title)
        if native_thai(meta['user']):
            return {'type': 'human', 'provider': 'Lingua Libre (Wikimedia Commons)', 'source_url': meta['page'],
                    'audio_url': meta['url'], 'source_text': entry.thai, 'speaker': files[0]['speaker'],
                    'licence': meta['licence'] or 'CC BY-SA 4.0',
                    'attribution': f'{meta["artist"] or files[0]["speaker"]}, {meta["page"]}'}
    for name in wiki.get(entry.thai, {}).get('audio', []):
        meta = commons_meta('File:' + name)
        if not native_thai(meta['user']):
            continue  # README §7: Commons recordings only from speakers who declare native Thai
        return {'type': 'human', 'provider': 'Wikimedia Commons (linked from Wiktionary)', 'source_url': meta['page'],
                'audio_url': meta['url'], 'source_text': entry.thai, 'speaker': meta['artist'] or 'unnamed',
                'licence': meta['licence'], 'attribution': f'{meta["artist"]}, {meta["page"]}'}
    return None


def human_sentence(text: str, sources) -> dict | None:
    _, lingo_norm, tat_norm, _, _ = sources
    key = normal(text)
    if key in lingo_norm:
        item = sorted(lingo_norm[key], key=lambda x: x['entry_url'])[0]
        return {'type': 'human', 'provider': 'Lingopolo', 'source_url': item['entry_url'], 'audio_url': item['audio_url'],
                'source_text': item['thai'], 'source_english': item['english'], 'speaker': 'Lingopolo (speaker not named)',
                'licence': 'CC BY-NC-SA 4.0', 'attribution': f'Lingopolo, {item["entry_url"]}'}
    if key in tat_norm:
        item = sorted(tat_norm[key], key=lambda x: int(x['audio_id']))[0]
        return {'type': 'human', 'provider': 'Tatoeba', 'source_url': f'https://tatoeba.org/en/sentences/show/{item["sid"]}',
                'audio_url': f'https://tatoeba.org/audio/download/{item["audio_id"]}', 'source_text': item['thai'],
                'speaker': item['username'], 'licence': 'CC BY 4.0',
                'attribution': f'{item["username"]} (Tatoeba audio #{item["audio_id"]}), CC BY 4.0'}
    return None


async def synthesise(text: str, voice: str, raw: Path, semaphore: asyncio.Semaphore):
    import edge_tts
    async with semaphore:
        for attempt in range(4):
            try:
                tmp = raw.with_suffix('.part')
                await asyncio.wait_for(edge_tts.Communicate(text, voice).save(str(tmp)), timeout=60)
                if tmp.stat().st_size < 1000:
                    raise ValueError('empty synthesis')
                tmp.rename(raw)
                return
            except Exception:  # noqa: BLE001 - retry any service hiccup
                if attempt == 3:
                    raise
                await asyncio.sleep(3 * (attempt + 1))


def plan(entries, sources, roles):
    jobs = []
    for entry in entries:
        if 'word' in roles:
            human = human_word(entry, sources)
            voice = MALE_VOICE if entry.thai in MALE_WORDS else FEMALE_VOICE
            jobs.append((entry, 'word', entry.thai, human, voice))
        if 'sentence' in roles and entry.tokens:
            text = entry.sentence
            human = human_sentence(text, sources)
            voice = MALE_VOICE if {base(t) for t in entry.tokens} & MALE else FEMALE_VOICE
            jobs.append((entry, 'sentence', text, human, voice))
    return jobs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--roles', default='word,sentence')
    parser.add_argument('--limit', type=int, default=0)
    args = parser.parse_args()
    roles = set(args.roles.split(','))
    for folder in (CACHE / 'raw', CACHE / 'tts', MEDIA):
        folder.mkdir(parents=True, exist_ok=True)
    entries = load_entries()
    if args.limit:
        entries = entries[:args.limit]
    sources = load_sources()
    old = {(m['entry_id'], m['role']): m for m in json.loads(MANIFEST.read_text())} if MANIFEST.exists() else {}
    manifest = {k: v for k, v in old.items() if k[1] not in roles}
    jobs = plan(entries, sources, roles)
    missing = []
    # 1. Human downloads, one connection per host.
    for entry, role, text, human, voice in jobs:
        if not human:
            continue
        ext = Path(human['audio_url'].split('?')[0]).suffix.lower() or '.mp3'
        raw = CACHE / 'raw' / (hashlib.sha256(human['audio_url'].encode()).hexdigest()[:24] + ext)
        if not raw.exists():
            try:
                raw.write_bytes(polite_get(human['audio_url'], 1.0 if 'lingopolo' in human['audio_url'] else 1.5))
            except Exception as exc:  # noqa: BLE001
                missing.append({'entry_id': entry.id, 'role': role, 'text': text, 'error': f'download failed: {exc}'})
                human.clear()
                continue
        human['raw'] = str(raw.relative_to(ROOT))
        print('human', role, entry.position, entry.id, flush=True)
    # 2. Synthesis for everything without a usable human recording.
    to_synth = {}
    for entry, role, text, human, voice in jobs:
        if not human:
            raw = CACHE / 'tts' / (hashlib.sha256(f'{voice}|{text}'.encode()).hexdigest()[:24] + '.mp3')
            if not raw.exists():
                to_synth[raw] = (text, voice)

    async def run_tts():
        semaphore = asyncio.Semaphore(2)
        async def one(raw, text, voice):
            try:
                await synthesise(text, voice, raw, semaphore)
                print('tts', voice, text, flush=True)
            except Exception as exc:  # noqa: BLE001
                missing.append({'text': text, 'voice': voice, 'error': f'synthesis failed: {exc}'})
        await asyncio.gather(*(one(raw, t, v) for raw, (t, v) in to_synth.items()))
    if to_synth:
        asyncio.run(run_tts())
    # 3. Process, validate and record.
    for entry, role, text, human, voice in jobs:
        if human:
            raw = ROOT / human['raw']
            key = human['audio_url']
            record = {k: v for k, v in human.items() if k != 'raw'}
            record['original'] = human['raw']
        else:
            raw = CACHE / 'tts' / (hashlib.sha256(f'{voice}|{text}'.encode()).hexdigest()[:24] + '.mp3')
            if not raw.exists():
                missing.append({'entry_id': entry.id, 'role': role, 'text': text, 'error': 'no audio'})
                continue
            key = f'{voice}|{text}'
            record = {'type': 'synthetic', 'provider': 'Microsoft Edge TTS (edge-tts 7.2.8)', 'voice': voice,
                      'speaker': VOICE_INFO[voice], 'source_url': '', 'audio_url': '', 'source_text': text,
                      'licence': TTS_LICENCE, 'attribution': f'Synthetic speech: Microsoft Edge TTS, voice {voice}',
                      'original': str(raw.relative_to(ROOT))}
        name = file_name(role, key)
        dest = MEDIA / name
        if not dest.exists():
            processing = process(raw, dest)
        else:
            processing = {'trimmed': True, **ffprobe(dest)}
        if not decode_ok(dest) or not 0.2 <= processing['duration'] <= 20:
            missing.append({'entry_id': entry.id, 'role': role, 'text': text, 'error': f'bad audio {processing}'})
            dest.unlink(missing_ok=True)
            continue
        previous = old.get((entry.id, role), {})
        manifest[(entry.id, role)] = {
            'entry_id': entry.id, 'position': entry.position, 'role': role, 'spoken_text': text, **record,
            'filename': name, 'sha256': hashlib.sha256(dest.read_bytes()).hexdigest(),
            'duration_seconds': round(processing['duration'], 3),
            'processing': 'trim leading/trailing silence below -45 dB; gain to about -19 dB mean, peak <= -1.5 dBFS; mono 44.1 kHz MP3 64 kbps',
            'retrieved_at': previous.get('retrieved_at') if previous.get('filename') == name else now(),
            'review_status': 'pending native review'}
    records = sorted(manifest.values(), key=lambda m: (m['position'], m['role'] != 'word'))
    MANIFEST.write_text(json.dumps(records, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    (ROOT / 'data' / 'missing-media.json').write_text(json.dumps(missing, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    summary = {}
    for m in records:
        summary.setdefault(m['role'], {}).setdefault(m['type'], 0)
        summary[m['role']][m['type']] += 1
    print(json.dumps({'records': len(records), 'by_role_type': summary, 'missing': len(missing)}, ensure_ascii=False))


if __name__ == '__main__':
    main()
