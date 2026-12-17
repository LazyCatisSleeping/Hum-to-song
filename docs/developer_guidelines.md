# Hum-to-Song Developer Guidelines

Use Python 3.12 and follow the [README](../README.md) to set up the environment. Run `python -m pytest -q` from the repository root, then follow the [browser verification steps](user_manual.md#verify-in-the-browser).

| Code | Responsibility |
| --- | --- |
| `app.py`, `src/audio_input.py`, `src/translations.py` | Select the audio source, render the multilingual interface, and display results for the currently selected clip. |
| `src/audio_processing.py` | Validate and decode the input, cap the duration, mix to one channel, and convert to a standard WAV. |
| `src/melody.py` | Estimate the stationary noise floor, reduce background noise, extract pYIN pitch, and select sustained notes. |
| `src/recognition.py` | Compare note-to-note pitch intervals, find plausible candidates, score subsequence similarity, and return ranked matches. |
| `src/database.py`, `src/catalog.py` | Maintain the SQLite catalog, seed example references, and import additional melodies. |
| `src/analysis_pipeline.py` | Connect preparation, denoising, pitch extraction, and matching. |

Sprint 4 adds tests for the chart switch, language previews, older packs, the three upload formats, a missing demo file, an unfamiliar tune and database errors. Automated tests also cover input validation, output format, denoising on repeatable noisy audio, pitch and pauses, catalog import, transposed excerpts, ranking, and Streamlit UI state after input and language changes. Test database files and generated clips are temporary. The Streamlit tests inject audio bytes into the recorder widget. A person still needs to verify browser microphone permissions and listen to the prepared and denoised clips.

The [GitHub Actions workflow](../.github/workflows/tests.yml) installs the dependencies on Ubuntu with Python 3.12 and runs the full suite. Use the [Actions run history](https://github.com/LazyCatisSleeping/Hum-to-song/actions) to verify the commit and branch attached to a run.
