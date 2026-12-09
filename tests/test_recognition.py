"""Regression tests across analysis, reference import, and song ranking."""

from dataclasses import replace
from io import BytesIO
import json

import numpy as np
import pytest
import soundfile as sf

from src.analysis_pipeline import analyze_audio
from src.audio_processing import TARGET_SAMPLE_RATE
from src.catalog import DEMO_CATALOG_PATH, load_catalog, synthesize_demo
from src.database import add_song, get_song, list_song_references, list_songs, store_references
from src.melody import extract_pitch, reduce_noise
from src.recognition import recognize_song

DEMOS = load_catalog(DEMO_CATALOG_PATH)


def test_denoise_preserves_fundamental_and_pitch_marks_pauses():
    rate = TARGET_SAMPLE_RATE
    time = np.arange(2 * rate) / rate
    tone = np.sin(2 * np.pi * 220 * time)
    noisy = 0.27 * tone * ((time >= 0.4) & (time <= 1.6))
    noisy += np.random.default_rng(32).normal(0, 0.035, time.shape)
    wav = BytesIO()
    sf.write(wav, noisy, rate, format='WAV', subtype='PCM_16')

    denoised = reduce_noise(wav.getvalue())
    filtered, out_rate = sf.read(BytesIO(denoised))
    assert (len(filtered), out_rate) == (len(noisy), rate)
    pause = (time > 0.1) & (time < 0.3)
    center = (time > 0.8) & (time < 1.2)
    assert np.std(filtered[pause]) < 0.85 * np.std(noisy[pause])
    assert np.dot(filtered[center], tone[center]) > 0.85 * np.dot(noisy[center], tone[center])

    track = extract_pitch(denoised)
    center_pitches = [value for at, value in zip(track.times, track.frequencies) if 0.8 < at < 1.2]
    assert all(value is not None and abs(value - 220) < 5 for value in center_pitches)
    assert all(value is None for at, value in zip(track.times, track.frequencies) if 0.1 < at < 0.3)
    assert b'time_seconds,pitch_hz,voiced' in track.csv_bytes()


@pytest.mark.parametrize('reference', DEMOS, ids=lambda reference: reference.key)
def test_demo_audio_through_sqlite_and_ranked_results(tmp_path, reference):
    analysis = analyze_audio('example.wav', synthesize_demo(reference), DEMOS, tmp_path / 'songs.db')
    assert analysis.notes == reference.notes
    assert analysis.matches[0].reference == reference
    assert analysis.matches[0].score == pytest.approx(1)


def test_transposed_excerpt_and_no_match():
    reference = DEMOS[0]
    excerpt = tuple(note + 7 for note in reference.notes[2:8])
    matches = recognize_song(excerpt, DEMOS)
    assert matches[0].reference == reference
    assert matches[0].score == pytest.approx(1)
    assert recognize_song((40, 52, 64, 76, 88, 100), DEMOS) == ()
    assert recognize_song((62, 64, 65), DEMOS) == ()


def test_import_references_preserves_old_catalog_rows_and_is_repeatable(tmp_path):
    db_path = tmp_path / 'songs.db'
    previous_song = add_song('Old title', 'Old artist', db_path=db_path)
    custom = replace(DEMOS[0], key='custom-one', artist='Team', title='First title')
    store_references([custom], db_path)
    custom = replace(custom, title='New title')
    store_references([custom], db_path)
    assert list_song_references(db_path) == (custom,)
    assert len(list_songs(db_path)) == 2
    assert get_song(previous_song, db_path)['title'] == 'Old title'


def test_rejects_invalid_and_duplicate_catalog_entries(tmp_path):
    path = tmp_path / 'catalog.json'
    entry = {'id': 'example', 'title': 'Example', 'artist': 'Team', 'notes': [60, 62, 64, 65]}
    path.write_text(json.dumps([entry, entry]), encoding='utf-8')
    with pytest.raises(ValueError, match='Duplicate catalog ID'):
        load_catalog(path)

    path.write_text(json.dumps([dict(entry, notes=[60, 62, 64, 128])]), encoding='utf-8')
    with pytest.raises(ValueError, match='MIDI notes'):
        load_catalog(path)


def test_import_audio_reference_and_recognize_transposed_hum(tmp_path):
    original = DEMOS[2]
    manifest = tmp_path / 'catalog.json'
    (tmp_path / 'reference.wav').write_bytes(synthesize_demo(original))
    manifest.write_text(json.dumps([{
        'id': 'custom', 'title': 'Custom Song', 'artist': 'Team', 'audio': 'reference.wav',
    }]), encoding='utf-8')
    references = load_catalog(manifest)
    assert references[0].notes == original.notes
    db_path = tmp_path / 'songs.db'
    store_references(references, db_path)

    shifted = replace(original, notes=tuple(note + 5 for note in original.notes[1:]))
    analysis = analyze_audio('hum.wav', synthesize_demo(shifted), (), db_path)
    assert analysis.matches[0].reference.title == 'Custom Song'
    assert analysis.matches[0].score == pytest.approx(1)
