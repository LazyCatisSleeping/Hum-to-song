"""Audio-level checks independent of microphone permissions."""

from io import BytesIO

import pytest
import soundfile as sf

from src.analysis_pipeline import analyze_audio
from src.catalog import DEMO_CATALOG_PATH, load_catalog, synthesize_demo

DEMOS = load_catalog(DEMO_CATALOG_PATH)


@pytest.mark.parametrize('fmt', ['WAV', 'OGG', 'FLAC'])
def test_reencoded_clip_keeps_match_and_csv(tmp_path, fmt):
    audio, rate = sf.read(BytesIO(synthesize_demo(DEMOS[0])))
    stream = BytesIO()
    sf.write(stream, audio, rate, format=fmt)
    result = analyze_audio('sample.' + fmt.lower(), stream.getvalue(), DEMOS, tmp_path / 'catalog.db')
    assert result.matches[0].reference.key == DEMOS[0].key
    assert len(result.pitch.csv_bytes().splitlines()) == len(result.pitch.times) + 1
    for wav in [result.prepared.wav_bytes, result.denoised_wav]:
        info = sf.info(BytesIO(wav))
        assert (info.channels, info.samplerate, info.subtype) == (1, 22050, 'PCM_16')
