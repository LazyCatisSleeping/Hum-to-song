"""Verify the user-facing upload, language, and recognition workflow."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

from src.catalog import DEMO_CATALOG_PATH, load_catalog, synthesize_demo

APP_PATH = Path(__file__).resolve().parents[1] / 'app.py'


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
    assert len(app.get('download_button')) == 3

    app.selectbox(key='language_selector').set_value('中文').run()
    assert not app.exception
    assert app.title[0].value == '哼唱歌曲识别'
    assert app.radio(key='audio_source').value == 'upload'
    assert app.dataframe[0].value.iloc[0]['歌曲'] == demo.title
    assert not app.button(key='submit_audio').proto.disabled

    app.file_uploader(key='audio_uploader').upload('bad.wav', b'bad audio', 'audio/wav').run()
    assert not app.dataframe
    assert not app.get('download_button')
    app.button(key='submit_audio').click().run()
    assert not app.exception
    assert app.error[0].value == '无法解码此音频文件。'
    assert not app.get('download_button')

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
    assert not app.get('download_button')
    demo = load_catalog(DEMO_CATALOG_PATH)[1]
    app.audio_input(key='audio_recorder').upload('recording.wav', synthesize_demo(demo)).run()
    app.button(key='submit_audio').click().run()
    assert not app.exception
    assert app.dataframe[0].value.iloc[0]['Song'] == demo.title
