"""Index Lingopolo's public Thai-English dictionary listing (Thai text -> human recordings).

Lingopolo content is CC BY-NC-SA 4.0 (https://lingopolo.org/copyright-information).
The crawl is deliberately gentle: one connection, a delay between requests, bounded
retries, timeouts, and an on-disk page cache so it is only ever done once. It reads
only the dictionary listing pages, which robots.txt does not disallow; it never uses
the site search.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote, unquote, urljoin

import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / '.cache' / 'lingopolo'
OUT = ROOT / 'data' / 'sources' / 'lingopolo-index.json'
BASE = 'https://lingopolo.org/thai/dictionary/thai-english/'
HEADERS = {'User-Agent': 'Mozilla/5.0 (personal Thai study deck preparation; low-rate crawler)'}
DELAY = 1.2


def fetch(url: str, session: requests.Session) -> str | None:
    CACHE.mkdir(parents=True, exist_ok=True)
    file = CACHE / (hashlib.sha256(url.encode()).hexdigest() + '.html')
    if file.exists():
        return file.read_text(encoding='utf-8')
    for attempt in range(4):
        try:
            time.sleep(DELAY)
            response = session.get(url, headers=HEADERS, timeout=30)
            if response.status_code == 404:
                return None
            response.raise_for_status()
            file.write_text(response.text, encoding='utf-8')
            return response.text
        except requests.RequestException as exc:
            if attempt == 3:
                print('giving up', url, exc, flush=True)
                return None
            time.sleep(5 * (attempt + 1))
    return None


def rows(html: str, page_url: str):
    soup = BeautifulSoup(html, 'html.parser')
    for tr in soup.select('table tr'):
        thai = tr.select_one('td.views-field-field-thai')
        audio = tr.select_one('audio[src]')
        title = tr.select_one('td.views-field-title a[href]')
        if not (thai and audio and title):
            continue
        yield {
            'thai': thai.get_text(' ', strip=True),
            'english': title.get_text(' ', strip=True),
            'entry_url': urljoin(page_url, title['href']),
            'audio_url': urljoin('https://lingopolo.org', audio['src']),
        }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--limit-letters', type=int, default=0)
    args = parser.parse_args()
    session = requests.Session()
    start = fetch(BASE + 'a', session)
    if not start:
        raise SystemExit('Could not load the Lingopolo dictionary index')
    letters = sorted(set(re.findall(r'href="(https://lingopolo\.org/thai/dictionary/thai-english/[^"/?]+)"', start)))
    letters = [u for u in letters if not u.endswith('/a')]
    if args.limit_letters:
        letters = letters[:args.limit_letters]
    entries, pages = {}, 0
    for letter_url in letters:
        first = fetch(letter_url, session)
        if not first:
            continue
        numbers = [int(n) for n in re.findall(r'\?page=%2C%2C%2C(\d+)', first)]
        last = max(numbers) if numbers else 0
        for n in range(0, last + 1):
            url = letter_url if n == 0 else letter_url + '?page=%2C%2C%2C' + str(n)
            html = first if n == 0 else fetch(url, session)
            pages += 1
            if not html:
                continue
            for row in rows(html, url):
                entries.setdefault(row['entry_url'], row)
        print(unquote(letter_url.rsplit('/', 1)[-1]), 'pages', last + 1, 'entries so far', len(entries), flush=True)
    by_thai: dict[str, list] = {}
    for row in entries.values():
        by_thai.setdefault(row['thai'], []).append(row)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        'source': 'https://lingopolo.org/thai/dictionary',
        'licence': 'CC BY-NC-SA 4.0 (Lingopolo); see licenses/README.md',
        'retrieved_at': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'listing_pages': pages,
        'entries': len(entries),
        'by_thai': dict(sorted(by_thai.items())),
    }, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print('wrote', OUT, 'entries', len(entries), 'distinct thai', len(by_thai), flush=True)


if __name__ == '__main__':
    main()
