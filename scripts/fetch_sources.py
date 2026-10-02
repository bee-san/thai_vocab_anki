"""Download the lexical source data used to rank and describe vocabulary.

Every download has a timeout, and the retrieval URL, date, size, checksum and licence
are written to data/sources/provenance.json. Large raw dumps stay in .cache/; only
small files or filtered extracts are committed under data/sources/.
"""
from __future__ import annotations

import bz2
import hashlib
import json
import re
import shutil
import tarfile
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / '.cache' / 'sources'
SOURCES = ROOT / 'data' / 'sources'
UA = {'User-Agent': 'ThaiVocabDeck/1.0 (personal study deck; github.com/bee-san)'}
PYTHAINLP = ROOT / '.venv/lib/python3.12/site-packages/pythainlp/corpus'

DOWNLOADS = {
    'opensubtitles_th_50k.txt': (
        'https://raw.githubusercontent.com/hermitdave/FrequencyWords/master/content/2018/th/th_50k.txt',
        'CC BY-SA 4.0 (FrequencyWords content; derived from OpenSubtitles 2018)', True),
    'wiktionary_chula_top2000.wiki': (
        'https://en.wiktionary.org/w/index.php?title=Wiktionary:Frequency_lists/Thai_Chula&action=raw',
        'CC BY-SA 4.0 (Wiktionary)', True),
    'wiktionary_200_basic_thai_words.wiki': (
        'https://en.wiktionary.org/w/index.php?title=Appendix:200_basic_Thai_words&action=raw',
        'CC BY-SA 4.0 (Wiktionary)', True),
    'kaikki-thai.jsonl': (
        'https://kaikki.org/dictionary/Thai/kaikki.org-dictionary-Thai.jsonl',
        'CC BY-SA 4.0 and GFDL (Wiktionary, extracted by kaikki.org/wiktextract)', False),
    'tha_sentences.tsv.bz2': (
        'https://downloads.tatoeba.org/exports/per_language/tha/tha_sentences.tsv.bz2',
        'CC BY 2.0 FR (Tatoeba sentences)', False),
    'tha-eng_links.tsv.bz2': (
        'https://downloads.tatoeba.org/exports/per_language/tha/tha-eng_links.tsv.bz2',
        'CC BY 2.0 FR (Tatoeba links)', False),
    'eng_sentences.tsv.bz2': (
        'https://downloads.tatoeba.org/exports/per_language/eng/eng_sentences.tsv.bz2',
        'CC BY 2.0 FR (Tatoeba sentences)', False),
    'sentences_with_audio.tar.bz2': (
        'https://downloads.tatoeba.org/exports/sentences_with_audio.tar.bz2',
        'Metadata; each recording carries its own licence column', False),
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def download(name: str, url: str) -> Path:
    CACHE.mkdir(parents=True, exist_ok=True)
    dest = CACHE / name
    if dest.exists() and dest.stat().st_size:
        return dest
    for attempt in range(3):
        try:
            with requests.get(url, headers=UA, timeout=60, stream=True) as response:
                response.raise_for_status()
                tmp = dest.with_suffix(dest.suffix + '.part')
                with tmp.open('wb') as out:
                    for chunk in response.iter_content(1 << 16):
                        out.write(chunk)
                tmp.rename(dest)
                return dest
        except requests.RequestException:
            if attempt == 2:
                raise
            time.sleep(3 * (attempt + 1))
    raise RuntimeError(url)


def tatoeba_extract(prov: dict):
    """Thai sentences with English translations and audio metadata (filtered, small)."""
    def lines(name):
        with bz2.open(CACHE / name, 'rt', encoding='utf-8') as handle:
            for line in handle:
                yield line.rstrip('\n').split('\t')
    thai = {row[0]: row[2] for row in lines('tha_sentences.tsv.bz2')}
    links: dict[str, list[str]] = {}
    for row in lines('tha-eng_links.tsv.bz2'):
        links.setdefault(row[0], []).append(row[1])
    wanted_eng = {e for v in links.values() for e in v}
    english = {row[0]: row[2] for row in lines('eng_sentences.tsv.bz2') if row[0] in wanted_eng}
    with tarfile.open(CACHE / 'sentences_with_audio.tar.bz2') as tar:
        member = next(m for m in tar.getmembers() if m.name.endswith('.csv'))
        raw = tar.extractfile(member).read().decode('utf-8')
    audio: dict[str, list[dict]] = {}
    for line in raw.splitlines():
        parts = line.split('\t')
        if parts[0] in thai:
            audio.setdefault(parts[0], []).append({
                'audio_id': parts[1], 'username': parts[2],
                'licence': None if parts[3] in ('', '\\N') else parts[3],
                'attribution_url': None if len(parts) < 5 or parts[4] in ('', '\\N') else parts[4]})
    out = {sid: {'thai': text, 'english': [english[e] for e in links.get(sid, []) if e in english],
                 'audio': audio.get(sid, [])} for sid, text in thai.items()}
    target = SOURCES / 'tatoeba-thai.json'
    target.write_text(json.dumps(out, ensure_ascii=False, indent=0) + '\n', encoding='utf-8')
    prov['tatoeba-thai.json'] = {
        'derived_from': ['tha_sentences.tsv.bz2', 'tha-eng_links.tsv.bz2', 'eng_sentences.tsv.bz2', 'sentences_with_audio.tar.bz2'],
        'licence': 'Sentences CC BY 2.0 FR; recordings per-row licence (only CC BY 4.0 rows are used)',
        'sentences': len(out), 'with_audio': sum(1 for v in out.values() if v['audio']),
        'sha256': sha256(target)}


def lingua_libre(prov: dict):
    """List Lingua Libre Thai recordings (word -> files) through the Commons API."""
    files, cont = [], None
    while True:
        params = {'action': 'query', 'list': 'categorymembers', 'cmtype': 'file', 'cmlimit': '500',
                  'cmtitle': 'Category:Lingua_Libre_pronunciation-tha', 'format': 'json'}
        if cont:
            params['cmcontinue'] = cont
        data = requests.get('https://commons.wikimedia.org/w/api.php', params=params, headers=UA, timeout=30).json()
        files += [m['title'] for m in data['query']['categorymembers']]
        cont = data.get('continue', {}).get('cmcontinue')
        if not cont:
            break
        time.sleep(1)
    words: dict[str, list[dict]] = {}
    for title in files:
        match = re.match(r'File:LL-Q9217 \(tha\)-(.+?)-(.+)\.(wav|ogg|flac|mp3)$', title)
        if match:
            words.setdefault(match.group(2), []).append({'speaker': match.group(1), 'file': title})
    target = SOURCES / 'lingualibre-thai.json'
    target.write_text(json.dumps(words, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    prov['lingualibre-thai.json'] = {'url': 'https://commons.wikimedia.org/wiki/Category:Lingua_Libre_pronunciation-tha',
                                    'licence': 'Per file (Lingua Libre recordings are normally CC BY-SA 4.0)',
                                    'files': len(files), 'words': len(words), 'sha256': sha256(target)}


def main():
    SOURCES.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc).isoformat(timespec='seconds')
    prov_file = SOURCES / 'provenance.json'
    prov = json.loads(prov_file.read_text()) if prov_file.exists() else {}
    for name in ('tnc_freq.txt', 'ttc_freq.txt'):
        shutil.copyfile(PYTHAINLP / name, SOURCES / name)
        prov[name] = {'url': f'https://github.com/PyThaiNLP/pythainlp/blob/v5.3.8/pythainlp/corpus/{name}',
                      'licence': 'CC0 1.0 (PyThaiNLP corpus licence)', 'package': 'pythainlp==5.3.8',
                      'sha256': sha256(SOURCES / name), 'retrieved_at': now}
    for name, (url, licence, commit) in DOWNLOADS.items():
        path = download(name, url)
        if commit:
            shutil.copyfile(path, SOURCES / name)
        prov[name] = {'url': url, 'licence': licence, 'bytes': path.stat().st_size,
                      'sha256': sha256(path), 'committed': commit,
                      'retrieved_at': prov.get(name, {}).get('retrieved_at', now)}
    tatoeba_extract(prov)
    lingua_libre(prov)
    prov_file.write_text(json.dumps(prov, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: {x: v[x] for x in v if x in ('bytes', 'licence', 'sentences', 'with_audio', 'words')}
                      for k, v in prov.items()}, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
