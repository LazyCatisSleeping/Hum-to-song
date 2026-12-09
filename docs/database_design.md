# Song Catalog

The app stores catalog metadata and reference melodies in `songs.db` in the working directory. The `songs` table keeps the Sprint 2 schema for song ID, title, artist, source, and creation time. The `song_melodies` table links a song ID to a unique catalog key and an ordered list of MIDI notes. Historical catalog entries remain available through the metadata helpers. Matching searches entries with reference melodies.

## Import reference melodies

Create a UTF-8 JSON file containing one object per reference melody. Include a stable `id`, a `title`, and an `artist`. The `notes` field accepts 4–256 ordered MIDI notes, each an integer between 0 and 127. The `source` field is optional.

```json
[
  {
    "id": "team-melody-01",
    "title": "Practice Melody",
    "artist": "Team 1",
    "source": "Team transcription",
    "notes": [60, 63, 67, 65, 62, 60]
  }
]
```

You can supply an `audio` filename in place of `notes`. Provide a WAV, FLAC, or OGG of a single clear melody, such as a recording of someone humming or playing the tune. Paths are relative to the JSON file unless absolute. The importer transcribes the first 30 seconds. Check the melody against a known hum after import.

From the same working directory used to start Streamlit, run `python -m src.catalog path/to/catalog.json`. If needed, pass `--database path/to/songs.db` to choose a database file. Importing an existing reference ID updates that entry. The app loads the included original demo references by their `demo:` IDs when it first needs a catalog. Use distinct IDs for your own references.

Matching compares the intervals between adjacent notes, so someone humming the same melody in another key can still find it. Alignment can start partway through a reference. The app shows up to five candidates with a similarity of at least 70%. Review this cutoff against a set of known hums from the intended song catalog.
