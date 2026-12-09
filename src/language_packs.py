"""Load and validate downloadable interface translations."""

import json
from pathlib import Path
from string import Formatter

from src.translations import TRANSLATIONS

LANGUAGE_CATALOG = Path(__file__).resolve().parents[1] / 'locales'
DEFAULT_LABELS = TRANSLATIONS['English']
MAX_PACK_BYTES = 32 * 1024
WAV_FIELDS = {('rate', ','), ('duration', '.2f')}


class LanguagePackError(ValueError):
    """An invalid or reserved interface pack."""


def read_language_pack(content: bytes) -> tuple[str, dict[str, str]]:
    """Validate a complete pack before exposing it in the language selector."""
    if len(content) > MAX_PACK_BYTES:
        raise LanguagePackError('pack_invalid')
    try:
        data = json.loads(content.decode('utf-8-sig'))
    except (UnicodeError, ValueError, RecursionError) as exc:
        raise LanguagePackError('pack_invalid') from exc
    if not isinstance(data, dict):
        raise LanguagePackError('pack_invalid')
    name = data.get('name')
    messages = data.get('messages')
    if not isinstance(name, str):
        raise LanguagePackError('pack_invalid')
    name = name.strip()
    if not name or len(name) > 40 or not name.isprintable():
        raise LanguagePackError('pack_invalid')
    if name.casefold() in {language.casefold() for language in TRANSLATIONS}:
        raise LanguagePackError('pack_reserved')
    if not isinstance(messages, dict) or messages.keys() != DEFAULT_LABELS.keys():
        raise LanguagePackError('pack_invalid')
    if any(not isinstance(text, str) or not text.strip() for text in messages.values()):
        raise LanguagePackError('pack_invalid')
    try:
        fields = [
            (field, spec, conversion)
            for _, field, spec, conversion in Formatter().parse(messages['wav_details'])
            if field is not None
        ]
    except ValueError as exc:
        raise LanguagePackError('pack_invalid') from exc
    if {(field, spec) for field, spec, _ in fields} != WAV_FIELDS or any(conversion for _, _, conversion in fields):
        raise LanguagePackError('pack_invalid')
    return name, messages


def downloadable_language_packs() -> dict[str, tuple[str, bytes]]:
    """Return the UTF-8 template and each language file curated in the project."""
    template = json.dumps({'name': 'My language', 'messages': DEFAULT_LABELS}, ensure_ascii=False, indent=2)
    packs = {}
    for file in sorted(LANGUAGE_CATALOG.glob('*.json')):
        content = file.read_bytes()
        name, _ = read_language_pack(content)
        packs[name] = (file.name, content)
    packs[''] = ('language-template.json', template.encode('utf-8'))
    return packs
