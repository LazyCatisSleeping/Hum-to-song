"""Record, analyze, and identify a hummed melody with Streamlit."""

from hashlib import sha256
from pathlib import Path

import streamlit as st

from src.analysis_pipeline import AudioAnalysis, analyze_audio
from src.audio_input import choose_audio
from src.audio_processing import AudioPreparationError
from src.catalog import DEMO_CATALOG_PATH, load_catalog
from src.database import MIN_REFERENCE_NOTES
from src.language_packs import LanguagePackError, downloadable_language_packs, read_language_pack
from src.translations import TRANSLATIONS

ROOT = Path(__file__).resolve().parent
HERO_WAVE_AMPLITUDES = (
    8, 15, 10, 22, 35, 21, 46, 62, 40, 27, 12, 18, 31, 16, 32, 50, 66, 84,
    56, 35, 24, 13, 18, 39, 31, 59, 71, 49, 30, 18, 27, 15, 10, 17, 8,
)


def choose_language() -> dict[str, str]:
    imported = st.session_state.get('imported_languages', {})
    languages = TRANSLATIONS | imported
    if next_language := st.session_state.pop('next_language', None):
        st.session_state['language_selector'] = next_language

    with st.container(key='language_toolbar'):
        selector, manager = st.columns([1, 1], gap='small', vertical_alignment='bottom')
        current = st.session_state.get('language_selector', 'English')
        with selector:
            selected = st.selectbox(languages[current]['language'], list(languages), key='language_selector')
        labels = languages[selected]
        with manager, st.popover(labels['language_packs'], icon=':material/language:', width='stretch'):
            for name, (filename, data) in downloadable_language_packs().items():
                title = name or labels['pack_template']
                st.download_button(
                    f"{labels['pack_download']} · {title}", data, filename, 'application/json',
                    key=f'language_pack_download_{filename}', on_click='ignore',
                )
            upload = st.file_uploader(labels['pack_upload'], type='json', max_upload_size=1, key='language_pack_upload')
            if st.button(labels['pack_import'], key='language_pack_import', disabled=upload is None):
                try:
                    name, messages = read_language_pack(upload.getvalue())
                except LanguagePackError as error:
                    st.error(labels[str(error)])
                else:
                    st.session_state['imported_languages'] = imported | {name: messages}
                    st.session_state['next_language'] = name
                    st.rerun()
    return labels


def show_header(labels: dict[str, str]) -> None:
    with st.container(key='recognition_hero'):
        st.title(labels['title'])
        st.caption(labels['notice'])
        bars = ''.join(f'<span style="--amplitude:{height}%"></span>' for height in HERO_WAVE_AMPLITUDES)
        st.html(f'<div class="hero-waveform" aria-hidden="true">{bars}</div>')


def show_analysis(result: AudioAnalysis, labels: dict[str, str]) -> None:
    before, after = st.columns(2)
    with before:
        st.subheader(labels['prepared'])
        st.caption(labels['wav_details'].format(rate=result.prepared.sample_rate, duration=result.prepared.duration_seconds))
        st.audio(result.prepared.wav_bytes, format='audio/wav')
        st.download_button(
            labels['download_prepared'], result.prepared.wav_bytes, 'prepared_humming.wav', 'audio/wav',
            icon=':material/download:',
        )
    with after:
        st.subheader(labels['denoised'])
        st.caption(labels['wav_details'].format(rate=result.prepared.sample_rate, duration=result.prepared.duration_seconds))
        st.audio(result.denoised_wav, format='audio/wav')
        st.download_button(
            labels['download_denoised'], result.denoised_wav, 'denoised_humming.wav', 'audio/wav',
            icon=':material/download:',
        )

    st.subheader(labels['pitch'])
    if any(frequency is not None for frequency in result.pitch.frequencies):
        times, frequencies = labels['time_seconds'], labels['pitch_hz']
        st.line_chart({times: result.pitch.times, frequencies: result.pitch.frequencies}, x=times, y=frequencies)
    else:
        st.info(labels['no_pitch'])
    st.download_button(
        labels['download_pitch'], result.pitch.csv_bytes(), 'humming_pitch.csv', 'text/csv',
        icon=':material/show_chart:',
    )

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


def show_audio_workspace(labels: dict[str, str]) -> None:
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

    if st.button(
        labels['submit'], key='submit_audio', type='primary', icon=':material/graphic_eq:', disabled=selected is None,
    ):
        st.session_state.pop('audio_analysis', None)
        st.session_state.pop('audio_error', None)
        try:
            with st.spinner(labels['working']):
                st.session_state['audio_analysis'] = analyze_audio(selected.filename, selected.content, demos)
        except AudioPreparationError as exc:
            st.session_state['audio_error'] = exc.code

    if error := st.session_state.get('audio_error'):
        st.error(labels[error])


def main():
    st.set_page_config(page_title='Hum-to-Song Recognition', page_icon='🎵', layout='wide')
    st.html(f"<style>{(ROOT / 'assets' / 'theme.css').read_text(encoding='utf-8')}</style>")
    labels = choose_language()
    show_header(labels)
    with st.container(key='audio_workspace'):
        show_audio_workspace(labels)
    if result := st.session_state.get('audio_analysis'):
        with st.container(key='analysis_result'):
            st.success(labels['success'])
            show_analysis(result, labels)
    st.html('''
        <footer class="artwork-credit">
            <a href="https://commons.wikimedia.org/wiki/File:Blu-Escape-Album-Cover-Hank-Hehmsoth-2024.webp">
                Blu-Escape · Hank Hehmsoth / Time Space Fabrics
            </a>
            <span aria-hidden="true"> · </span>
            <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>
        </footer>
    ''')


if __name__ == '__main__':
    main()
