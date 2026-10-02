"""Collect release assets in build/release/ and write SHA256SUMS.

Assets: the full and pilot .apkg files, and a guide + offline preview zip (Start Here,
card previews, backend-rendered sample, fonts, every packaged recording, validation
reports). Every zip is integrity-checked after writing.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from deck import FONTS, FULL, PILOT  # noqa: E402

BUILD = ROOT / 'build'
OUT = BUILD / 'release'
GUIDE_ZIP = 'Thai_From_Zero_1.5K_Guide_and_Preview.zip'


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name in (FULL, PILOT):
        shutil.copyfile(BUILD / name, OUT / name)
    notes = json.loads((BUILD / 'notes.json').read_text(encoding='utf-8'))
    audio = sorted({n[r]['filename'] for n in notes for r in ('word_audio', 'sentence_audio')})
    with zipfile.ZipFile(OUT / GUIDE_ZIP, 'w', zipfile.ZIP_DEFLATED) as z:
        for name in ('Start_Here.html', 'Card_Preview.html', 'Pilot_Preview.html', 'Native_Anki_Preview.html',
                     'validation-report.json', 'anki-validation.json', 'visual-validation.json', 'build-summary.json'):
            z.write(BUILD / name, name)
        for name in FONTS + audio:
            z.write(BUILD / name, name, compress_type=zipfile.ZIP_STORED)
        z.write(ROOT / 'docs' / 'WORDS.md', 'WORDS.md')
        z.write(ROOT / 'SOURCES.md', 'SOURCES.md')
    for path in OUT.glob('*.zip'):
        with zipfile.ZipFile(path) as z:
            assert z.testzip() is None, path
    for path in OUT.glob('*.apkg'):
        with zipfile.ZipFile(path) as z:
            assert z.testzip() is None, path
    sums = '\n'.join(f'{sha256(p)}  {p.name}' for p in sorted(OUT.iterdir()) if p.name != 'SHA256SUMS') + '\n'
    (OUT / 'SHA256SUMS').write_text(sums, encoding='utf-8')
    print(sums)
    for p in sorted(OUT.iterdir()):
        print(f'{p.stat().st_size:>12,}  {p.name}')


if __name__ == '__main__':
    main()
