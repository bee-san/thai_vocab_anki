"""Browser checks with headless Chromium (Playwright): layout, fonts, contrast, playback.

  * every card preview (front + answer) at 320, 390 and 1024 px, light and dark:
    no horizontal overflow, bundled fonts loaded, Thai line height >= 1.6
  * WCAG contrast of text, muted text, accent and highlight colours in both themes
  * real playback of representative human and synthetic word/sentence recordings
  * the Start Here guide fits at 320 and 1024 px; the backend-rendered native preview loads
  * screenshots (<= 1280 px wide) in docs/images/
Writes build/visual-validation.json.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from th15k.templates import CSS  # noqa: E402

BUILD = ROOT / 'build'
IMAGES = ROOT / 'docs' / 'images'
CHROME = os.environ.get('CHROMIUM_PATH', str(Path.home() / '.cache/puppeteer/chrome/linux-153.0.8010.36/chrome-linux64/chrome'))


def luminance(hex_colour: str) -> float:
    rgb = [int(hex_colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a: str, b: str) -> float:
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return round((la + 0.05) / (lb + 0.05), 2)


def theme_vars() -> dict:
    blocks = re.findall(r'([^{}]+)\{([^{}]*--paper:#[^{}]*)\}', CSS)
    themes = {}
    for selector, body in blocks:
        name = 'dark' if 'nightMode' in selector else 'light'
        themes[name] = dict(re.findall(r'--([\w-]+):(#[0-9a-fA-F]{6})', body))
    return themes


def contrast_report() -> dict:
    pairs = [('ink', 'paper'), ('muted', 'paper'), ('accent', 'paper'), ('hl', 'hl-bg'), ('ink', 'panel'),
             ('muted', 'panel'), ('ink', 'chip'), ('muted', 'chip'), ('accent', 'panel')]
    out = {}
    for theme, v in theme_vars().items():
        out[theme] = {f'{a} on {b}': contrast(v[a], v[b]) for a, b in pairs}
    return out


def main():
    IMAGES.mkdir(parents=True, exist_ok=True)
    report = {'actual_mobile_clients_tested': False}
    contrasts = contrast_report()
    report['contrast'] = contrasts
    low = {t: {k: v for k, v in c.items() if v < 4.5} for t, c in contrasts.items()}
    assert not any(low.values()), f'contrast below WCAG AA 4.5:1: {low}'
    errors = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=CHROME, headless=True)
        context = browser.new_context(device_scale_factor=1)
        page = context.new_page()
        page.on('pageerror', lambda err: errors.append(str(err)))
        layouts = []
        page.goto((BUILD / 'Card_Preview.html').as_uri(), wait_until='domcontentloaded', timeout=180000)
        page.evaluate('document.fonts.ready')
        count = page.locator('section.pair').count()
        assert count == 1500, count
        for font in ('TH15K Looped', 'TH15K Modern', 'TH15K Sans'):
            page.evaluate('f => document.fonts.load("32px \\"" + f + "\\"")', font)
            assert page.evaluate('f => document.fonts.check("32px \\"" + f + "\\"")', font), font
        # Open every details element so expanded content is measured too.
        page.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
        for dark in (False, True):
            page.evaluate("d => document.querySelectorAll('.card').forEach(c => c.classList.toggle('nightMode', d))", dark)
            for width in (320, 390, 1024):
                page.set_viewport_size({'width': width, 'height': 900})
                overflow = page.evaluate('''() => [...document.querySelectorAll('.card')].filter(c =>
                    c.scrollWidth > c.clientWidth + 1).map(c => c.closest('section').id)''')
                doc_ok = page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
                assert not overflow and doc_ok, (width, dark, overflow[:5])
                layouts.append({'width': width, 'dark': dark, 'cards': count, 'sides': count * 2, 'horizontal_overflow': 0})
        line_heights = page.evaluate('''() => [...document.querySelectorAll('.target, .sentence, .syl-thai')].slice(0, 300).map(el => {
            const s = getComputedStyle(el); return parseFloat(s.lineHeight) / parseFloat(s.fontSize); })''')
        assert min(line_heights) >= 1.6, min(line_heights)
        clipped = page.evaluate('''() => [...document.querySelectorAll('.thai')].filter(el => {
            const s = getComputedStyle(el); return s.overflow === 'hidden' || s.overflowY === 'hidden'; }).length''')
        assert clipped == 0
        report['layouts'] = layouts
        report['thai_line_height_min'] = round(min(line_heights), 2)
        report['fonts_loaded'] = True
        # Preview controls: search, answers toggle, dark mode.
        page.evaluate("document.querySelectorAll('details').forEach(d => d.open = false)")
        page.evaluate("document.querySelectorAll('.card').forEach(c => c.classList.remove('nightMode'))")
        page.set_viewport_size({'width': 390, 'height': 900})
        page.fill('#q', 'ห้องน้ำ')
        visible = page.locator('section.pair:visible').count()
        assert 1 <= visible < 100 and page.locator('section[id="card-ห้องน้ำ"]').is_visible(), visible
        page.fill('#q', '')
        assert page.locator('section.pair:visible').count() == 1500
        report['preview_search'] = {'query': 'ห้องน้ำ', 'visible_cards': visible}
        # Real playback of representative recordings.
        notes = {n['id']: n for n in json.loads((BUILD / 'notes.json').read_text(encoding='utf-8'))}
        human_word = 'กิน'
        synthetic_word = next(i for i, n in notes.items() if n['word_audio']['type'] == 'synthetic')
        human_sentence = next(i for i, n in notes.items() if n['sentence_audio']['type'] == 'human' and n['sentence_audio']['provider'] == 'Lingopolo')
        tatoeba_sentence = next((i for i, n in notes.items() if n['sentence_audio']['provider'] == 'Tatoeba'), None)
        synthetic_sentence = next(i for i, n in notes.items() if n['sentence_audio']['type'] == 'synthetic')
        played = []
        for entry, index, kind in [(human_word, 0, 'human word'), (synthetic_word, 0, 'synthetic word'),
                                   (human_sentence, 1, 'human sentence (Lingopolo)'),
                                   (tatoeba_sentence, 1, 'human sentence (Tatoeba)'),
                                   (synthetic_sentence, 1, 'synthetic sentence')]:
            if not entry:
                continue
            audio = page.locator(f'section[id="card-{entry}"] .answer-side audio').nth(index)
            result = audio.evaluate('''async el => { el.load(); await el.play();
                await new Promise(r => setTimeout(r, 250)); const s = {duration: el.duration, played: el.currentTime,
                error: el.error ? el.error.message : null, src: el.getAttribute('src')}; el.pause(); return s; }''')
            assert result['played'] > 0 and result['duration'] > 0 and not result['error'], (entry, result)
            played.append({'entry': entry, 'kind': kind, **result})
        report['browser_audio'] = played
        # Screenshots from the real templates.
        page.add_style_tag(content='nav{display:none} .pair{padding:0;border:0} .pair .card{box-shadow:none;border-radius:0}')
        shots = [('กิน', 'front', False, 390, 'front-mobile.png'), ('กิน', 'answer', False, 390, 'answer-mobile.png'),
                 ('ทราบ', 'answer', False, 390, 'read-as-mobile.png'), ('ห้องน้ำ', 'answer', True, 390, 'answer-dark-mobile.png'),
                 ('มหาวิทยาลัย', 'answer', False, 320, 'long-word-320.png'), ('เข้าใจ', 'answer', False, 1024, 'answer-desktop.png')]
        for entry, side, dark, width, name in shots:
            page.set_viewport_size({'width': width, 'height': 1000})
            page.evaluate("d => document.querySelectorAll('.card').forEach(c => c.classList.toggle('nightMode', d))", dark)
            selector = f'section[id="card-{entry}"] .{"front" if side == "front" else "answer"}-side'
            if name == 'read-as-mobile.png':
                page.evaluate(f"document.querySelectorAll('section[id=\"card-{entry}\"] details').forEach((d, i) => d.open = i > 0)")
            page.locator(selector).screenshot(path=str(IMAGES / name))
        page.evaluate("document.querySelectorAll('.card').forEach(c => c.classList.remove('nightMode'))")
        page.evaluate("document.querySelectorAll('details.roman').forEach(d => d.open = true)")
        page.set_viewport_size({'width': 390, 'height': 1000})
        page.locator('section[id="card-กิน"] .front-side').screenshot(path=str(IMAGES / 'front-romanisation-mobile.png'))
        report['screenshots'] = sorted(p.name for p in IMAGES.glob('*.png'))
        # Guide and native preview.
        for width in (320, 1024):
            page.set_viewport_size({'width': width, 'height': 900})
            page.goto((BUILD / 'Start_Here.html').as_uri())
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), width
        report['guide_no_overflow'] = [320, 1024]
        native = BUILD / 'Native_Anki_Preview.html'
        if native.exists():
            page.set_viewport_size({'width': 390, 'height': 1000})
            page.goto(native.as_uri())
            page.evaluate('document.fonts.ready')
            n = page.locator('section.card').count()
            assert n >= 1 and '[anki:play' not in page.locator('body').inner_text()
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
            page.locator('section.card').first.screenshot(path=str(IMAGES / 'native-anki-render.png'))
            report['native_anki_html_rendered'] = n
        assert not errors, errors
        report['page_errors'] = errors
        browser.close()
    widths = {}
    for png in IMAGES.glob('*.png'):
        with png.open('rb') as handle:
            head = handle.read(24)
        widths[png.name] = int.from_bytes(head[16:20], 'big')
    assert all(w <= 1280 for w in widths.values()), widths
    report['screenshot_widths'] = widths
    (BUILD / 'visual-validation.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False, indent=2)[:3000])


if __name__ == '__main__':
    main()
