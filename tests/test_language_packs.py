import json

import pytest

from src.language_packs import DEFAULT_LABELS, LanguagePackError, downloadable_language_packs, read_language_pack
from src.translations import TRANSLATIONS


def test_built_in_and_downloadable_packs_cover_the_same_controls():
    for labels in TRANSLATIONS.values():
        assert labels.keys() == DEFAULT_LABELS.keys()
        assert '22,050' in labels['wav_details'].format(rate=22050, duration=4.32)
    for name, (_, content) in downloadable_language_packs().items():
        actual_name, labels = read_language_pack(content)
        assert actual_name == (name or 'My language')
        assert labels.keys() == DEFAULT_LABELS.keys()


@pytest.mark.parametrize('wav_details', ['No placeholders', '{rate:{duration}}', '{rate:999999999} {duration:.2f}'])
def test_rejects_invalid_wav_formatting(wav_details):
    content = json.dumps({'name': 'Test', 'messages': DEFAULT_LABELS | {'wav_details': wav_details}}).encode()
    with pytest.raises(LanguagePackError, match='pack_invalid'):
        read_language_pack(content)
