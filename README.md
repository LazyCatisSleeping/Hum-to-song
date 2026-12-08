# Hum-to-Song Recognition

Team 1 — Escape From DDL | CPS 4301 Software Engineering

**Members:** Xinyue (Lily) Feng, Caiyue (Cary) Wang, and Marlon Cedeno.

See the [three-person Sprint 3 and Sprint 4 work split](UPLOAD_GUIDE.md).

Record a hum or upload a clip to compare it with a local song catalog. The app prepares the audio, reduces background noise, extracts pitch, and displays candidate songs ordered by melody similarity.

## Run locally

Use Python 3.12 for the same version as GitHub Actions. Run these commands from the project directory.

```bash
python -m venv .venv
# PowerShell: .\.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL from Streamlit, typically `http://localhost:8501`. Choose **Try a Demo Melody** and click **Analyze Melody** to try the full workflow. Four original example melodies are included and available on first use. Allow microphone access in your browser to record your own clip.

## What to try

| Stories | Steps |
| --- | --- |
| US-01–US-04 | Record a clip or upload WAV, FLAC, or OGG. Submit it, play the prepared WAV, and check its duration. Change the clip or submit an invalid WAV and check that the earlier result clears. |
| US-05 | Play the prepared and denoised versions of the same noisy hum. Listen for the melody in both versions. |
| US-06 | Check the pitch chart and CSV. The CSV time-aligns frequency in Hz and marks unvoiced frames. |
| US-07–US-11 | Analyze an example melody. Check that its song appears first, or import a catalog and compare a known melody with those references. |
| US-12 | Switch among English, 中文, and Español. Check labels, status messages, validation errors, and result headings. Open **More languages** to download and import the French pack or a template. |

The app accepts recordings and uploads up to 15 MiB and processes the first 30 seconds. Matching uses the reference melodies in the local catalog. Aim for at least four clear notes. The similarity score reflects how closely the detected melody aligns with a catalog entry.

## Tests and catalog

```bash
python -m pytest -q
python -m src.catalog path/to/catalog.json
```

See the [user manual](docs/user_manual.md) for browser checks, the [developer guidelines](docs/developer_guidelines.md) for test coverage and project structure, and the [database guide](docs/database_design.md) for the catalog format. [GitHub Actions](https://github.com/LazyCatisSleeping/Hum-to-song/actions) shows current CI results. Track formal acceptance and the client song library separately from the demo results.

See the [Sprint 3 feedback record](docs/sprint3_feedback.md) for the interface changes and album artwork credit.
