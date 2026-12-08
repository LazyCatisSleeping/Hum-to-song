# Team Work Split

Team 1 divides the Sprint 3 review and Sprint 4 closeout among three members. Review this split locally before publishing any changes. The assignments identify who reviews and follows up on each area. Record actual contributions in the team report.

## Xinyue (Lily) Feng — Audio input and bilingual interface

- Owns US-01, US-02, US-03, US-11, and US-12.
- Reviews `app.py`, `src/audio_input.py`, `src/translations.py`, `src/language_packs.py`, `locales/`, `assets/`, `static/`, and `.streamlit/config.toml`. Also reviews the UI and language tests, the user manual, and the Sprint 3 feedback record.
- In Sprint 4, check microphone permissions, recording, uploads, and result display in the browser. Verify that changing input clears the old result and that English, Chinese, Spanish, and imported French cover success and error cases.

## Caiyue (Cary) Wang — Audio processing and integration

- Owns US-04, US-05, US-06, and US-07.
- Reviews `src/audio_processing.py`, `src/melody.py`, `src/analysis_pipeline.py`, `tests/test_audio_processing.py`, `requirements.txt`, and `.github/workflows/tests.yml`.
- In Sprint 4, compare prepared and denoised recordings, confirm that pitch and pauses are captured correctly, and run the full test suite. Record reproducible audio checks for acceptance.

## Marlon Cedeno — Song catalog and matching

- Owns US-08, US-09, and US-10.
- Reviews `src/database.py`, `src/catalog.py`, `src/recognition.py`, `data/demo_catalog.json`, `tests/test_database.py`, and `docs/database_design.md`.
- In Sprint 4, confirm and import the client’s reference melodies. Check the ranking on known hums, excerpts in different keys, and songs outside the catalog.

## Shared review

Cary reviews the signal-processing cases in `tests/test_recognition.py`. Marlon reviews its catalog and ranking cases. Lily verifies the same results in the app. Review the acceptance checklist together and use [Developer Guidelines](docs/developer_guidelines.md) for local setup and tests.
