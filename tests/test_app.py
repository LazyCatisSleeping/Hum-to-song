"""Verify the user-facing upload, language, and recognition workflow."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

from src.catalog import DEMO_CATALOG_PATH, load_catalog, synthesize_demo
from src.language_packs import LANGUAGE_CATALOG

APP_PATH = Path(__file__).resolve().parents[1] / 'app.py'


def audio_downloads(app):
    return [button for button in app.get('download_button') if '-language_pack_download_' not in button.proto.id]


def test_upload_result_refreshes_and_translates(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    app = AppTest.from_file(APP_PATH, default_timeout=90).run()
    assert not app.exception
    assert app.title[0].value == 'Hum-to-Song Recognition'
    assert app.button(key='submit_audio').proto.disabled

    app.radio(key='audio_source').set_value('upload').run()
    demo = load_catalog(DEMO_CATALOG_PATH)[0]
    app.file_uploader(key='audio_uploader').upload('song.wav', synthesize_demo(demo), 'audio/wav').run()
    app.button(key='submit_audio').click().run()
    assert not app.exception
    assert app.dataframe[0].value.iloc[0]['Song'] == demo.title
    assert len(audio_downloads(app)) == 3

    app.selectbox(key='language_selector').set_value('中文').run()
    assert not app.exception
    assert app.title[0].value == '哼唱歌曲识别'
    assert app.radio(key='audio_source').value == 'upload'
    assert app.dataframe[0].value.iloc[0]['歌曲'] == demo.title
    assert not app.button(key='submit_audio').proto.disabled

    app.selectbox(key='language_selector').set_value('Español').run()
    assert not app.exception
    assert app.title[0].value == 'Reconoce canciones al tararear'
    assert app.button(key='submit_audio').label == 'Analizar melodía'
    assert app.dataframe[0].value.iloc[0]['Canción'] == demo.title

    app.file_uploader(key='audio_uploader').upload('bad.wav', b'bad audio', 'audio/wav').run()
    assert not app.dataframe
    assert not audio_downloads(app)
    app.button(key='submit_audio').click().run()
    assert not app.exception
    assert app.error[0].value == 'No se pudo decodificar este archivo de audio.'
    app.selectbox(key='language_selector').set_value('中文').run()
    assert app.error[0].value == '无法解码此音频文件。'
    assert not audio_downloads(app)

    app.selectbox(key='language_selector').set_value('English').run()
    assert app.error[0].value == 'Cannot decode this audio file.'
    app.radio(key='audio_source').set_value('record').run()
    assert not app.error
    assert app.button(key='submit_audio').proto.disabled


def test_demo_and_recording_use_the_same_recognition_workflow(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    app = AppTest.from_file(APP_PATH, default_timeout=90).run()
    app.radio(key='audio_source').set_value('demo').run()
    app.button(key='submit_audio').click().run()
    assert not app.exception
    assert app.dataframe[0].value.iloc[0]['Song'] == 'Morning Steps'

    app.radio(key='audio_source').set_value('record').run()
    assert not audio_downloads(app)
    demo = load_catalog(DEMO_CATALOG_PATH)[1]
    app.audio_input(key='audio_recorder').upload('recording.wav', synthesize_demo(demo)).run()
    app.button(key='submit_audio').click().run()
    assert not app.exception
    assert app.dataframe[0].value.iloc[0]['Song'] == demo.title


def test_user_can_import_a_downloadable_pack_and_keep_the_current_audio(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    app = AppTest.from_file(APP_PATH, default_timeout=90).run()
    app.radio(key='audio_source').set_value('demo').run()
    app.button(key='submit_audio').click().run()

    uploader = app.file_uploader(key='language_pack_upload')
    uploader.upload('invalid.json', b'{}', 'application/json').run()
    app.button(key='language_pack_import').click().run()
    assert 'follows the template' in app.error[0].value
    assert app.selectbox(key='language_selector').value == 'English'

    french = (LANGUAGE_CATALOG / 'fr.json').read_bytes()
    app.file_uploader(key='language_pack_upload').upload('fr.json', french, 'application/json').run()
    app.button(key='language_pack_import').click().run()
    assert not app.exception
    assert app.selectbox(key='language_selector').value == 'Français'
    assert app.title[0].value == 'Reconnaître une chanson en fredonnant'
    assert app.radio(key='audio_source').value == 'demo'
    assert app.dataframe[0].value.iloc[0]['Chanson'] == 'Morning Steps'
    assert len(audio_downloads(app)) == 3
