"""Render the note type's templates outside Anki (previews, screenshots, tests).

Supports the template syntax the deck uses: {{Field}}, {{#Field}}…{{/Field}} and
{{^Field}}…{{/Field}}. [sound:file] becomes an <audio> element for browsers.
"""
from __future__ import annotations

import re

from th15k.templates import BACK, FIELDS, FRONT

SECTION = re.compile(r'\{\{([#^])([^}]+)\}\}(.*?)\{\{/\2\}\}', re.S)
FIELD = re.compile(r'\{\{([^#^/][^}]*)\}\}')
SOUND = re.compile(r'\[sound:([^\]]+)\]')


def render(template: str, values: dict[str, str], browser_audio: bool = True) -> str:
    def section(match):
        kind, name, body = match.groups()
        filled = bool(values.get(name.strip(), '').strip())
        return body if filled == (kind == '#') else ''
    previous = None
    text = template
    while previous != text:
        previous, text = text, SECTION.sub(section, text)
    text = FIELD.sub(lambda m: values.get(m.group(1).strip(), ''), text)
    if browser_audio:
        text = SOUND.sub(lambda m: f'<audio controls preload="none" src="{m.group(1)}"></audio>', text)
    return text


def card_html(field_values: list[str], side: str, browser_audio: bool = True) -> str:
    values = dict(zip(FIELDS, field_values))
    return render(FRONT if side == 'front' else BACK, values, browser_audio)
