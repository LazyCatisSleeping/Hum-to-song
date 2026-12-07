"""Record, analyze, and identify a hummed melody with Streamlit."""

from hashlib import sha256
from pathlib import Path

import streamlit as st

from src.analysis_pipeline import AudioAnalysis, analyze_audio
from src.audio_input import choose_audio
from src.audio_processing import AudioPreparationError
from src.catalog import DEMO_CATALOG_PATH, load_catalog
from src.database import MIN_REFERENCE_NOTES
from src.translations import TRANSLATIONS


def show_analysis(result: AudioAnalysis, labels: dict[str, str]) -> None:
    before, after = st.columns(2)
    with before:
        st.subheader(labels['prepared'])
        st.caption(labels['wav_details'].format(rate=result.prepared.sample_rate, duration=result.prepared.duration_seconds))
        st.audio(result.prepared.wav_bytes, format='audio/wav')
        st.download_button(labels['download_prepared'], result.prepared.wav_bytes, 'prepared_humming.wav', 'audio/wav')
    with after:
        st.subheader(labels['denoised'])
        st.caption(labels['wav_details'].format(rate=result.prepared.sample_rate, duration=result.prepared.duration_seconds))
        st.audio(result.denoised_wav, format='audio/wav')
        st.download_button(labels['download_denoised'], result.denoised_wav, 'denoised_humming.wav', 'audio/wav')

    st.subheader(labels['pitch'])
    if any(frequency is not None for frequency in result.pitch.frequencies):
        times, frequencies = labels['time_seconds'], labels['pitch_hz']
        st.line_chart({times: result.pitch.times, frequencies: result.pitch.frequencies}, x=times, y=frequencies)
    else:
        st.info(labels['no_pitch'])
    st.download_button(labels['download_pitch'], result.pitch.csv_bytes(), 'humming_pitch.csv', 'text/csv')

    st.subheader(labels['results'])
    if result.matches is None:
        st.warning(labels['catalog_error'])
    elif len(result.notes) < MIN_REFERENCE_NOTES:
        st.info(labels['too_few_notes'])
    elif not result.matches:
        st.info(labels['no_match'])
    else:
        st.dataframe([
            {
                labels['song']: match.reference.title,
                labels['artist']: match.reference.artist,
                labels['similarity']: f'{match.score:.0%}',
            }
            for match in result.matches
        ], hide_index=True, width='stretch')


def main():
    st.set_page_config(page_title='Hum-to-Song Recognition', page_icon='🎵', layout='centered')
    language = st.selectbox('Language / 语言', list(TRANSLATIONS), key='language_selector')
    labels = TRANSLATIONS[language]
    st.title(labels['title'])
    st.caption(labels['notice'])

    demos = load_catalog(DEMO_CATALOG_PATH)
    source, selected = choose_audio(labels, demos)
    clip_key = None if selected is None else (selected.filename, sha256(selected.content).digest())
    selection = (source, clip_key)
    if st.session_state.get('audio_selection') != selection:
        st.session_state.pop('audio_analysis', None)
        st.session_state.pop('audio_error', None)
        st.session_state['audio_selection'] = selection

    if selected is not None:
        st.caption(labels['preview'])
        suffix = Path(selected.filename).suffix.lower()
        media_format = {'.flac': 'audio/flac', '.ogg': 'audio/ogg'}.get(suffix, 'audio/wav')
        st.audio(selected.content, format=media_format)

    if st.button(labels['submit'], key='submit_audio', type='primary', disabled=selected is None):
        st.session_state.pop('audio_analysis', None)
        st.session_state.pop('audio_error', None)
        try:
            with st.spinner(labels['working']):
                st.session_state['audio_analysis'] = analyze_audio(selected.filename, selected.content, demos)
        except AudioPreparationError as exc:
            st.session_state['audio_error'] = exc.code

    if error := st.session_state.get('audio_error'):
        st.error(labels[error])
    if result := st.session_state.get('audio_analysis'):
        st.success(labels['success'])
        show_analysis(result, labels)


if __name__ == '__main__':
    main()
