"""Load a local song library and generate the bundled demo melodies."""

import argparse
from io import BytesIO
import json
from pathlib import Path

from src.database import (
    DEFAULT_DB_PATH, MAX_REFERENCE_NOTES, MIN_REFERENCE_NOTES, SongReference, store_references,
)

DEMO_CATALOG_PATH = Path(__file__).resolve().parents[1] / 'data' / 'demo_catalog.json'


def load_catalog(path: Path) -> tuple[SongReference, ...]:
    entries = json.loads(path.read_text(encoding='utf-8-sig'))
    if not isinstance(entries, list):
        raise ValueError('The catalog must contain a JSON array.')

    references = []
    keys = set()
    for index, entry in enumerate(entries, start=1):
        if not isinstance(entry, dict):
            raise ValueError(f'Entry {index} must be an object.')
        required = [entry.get(field) for field in ('id', 'title', 'artist')]
        if any(not isinstance(value, str) or not value.strip() for value in required):
            raise ValueError(f'Entry {index} requires a nonempty id, title, and artist.')
        key, title, artist = (value.strip() for value in required)
        if key in keys:
            raise ValueError(f'Duplicate catalog ID: {key}')
        notes = entry.get('notes')
        audio_file = entry.get('audio')
        if audio_file is not None:
            if notes is not None or not isinstance(audio_file, str) or not audio_file.strip():
                raise ValueError(f'Entry {index} must provide either MIDI notes or one audio filename.')
            notes = list(notes_from_audio(path.parent / audio_file))
        if (
            not isinstance(notes, list)
            or not MIN_REFERENCE_NOTES <= len(notes) <= MAX_REFERENCE_NOTES
            or any(type(note) is not int or not 0 <= note <= 127 for note in notes)
        ):
            raise ValueError(f'Entry {index} requires {MIN_REFERENCE_NOTES}–{MAX_REFERENCE_NOTES} MIDI notes in the range 0–127.')
        source = entry.get('source')
        if source is not None and not isinstance(source, str):
            raise ValueError(f'Entry {index} source must be text.')
        references.append(SongReference(key, title, artist, tuple(notes), source))
        keys.add(key)
    return tuple(references)


def notes_from_audio(path: Path) -> tuple[int, ...]:
    """Transcribe one clean, monophonic catalog clip with the same pitch extractor."""
    from src.audio_processing import MAX_FILE_SIZE_BYTES, prepare_audio
    from src.melody import extract_notes, extract_pitch, reduce_noise

    if path.stat().st_size > MAX_FILE_SIZE_BYTES:
        raise ValueError(f'Reference audio exceeds 15 MiB: {path.name}')
    prepared = prepare_audio(path.name, path.read_bytes())
    return extract_notes(extract_pitch(reduce_noise(prepared.wav_bytes)))


def synthesize_demo(reference: SongReference) -> bytes:
    """Create a playable reference clip without bundling recordings."""
    import numpy as np
    import soundfile as sf

    from src.audio_processing import TARGET_SAMPLE_RATE

    rate = TARGET_SAMPLE_RATE
    time = np.arange(int(0.38 * rate)) / rate
    envelope = np.minimum(1, np.minimum(time, time[-1] - time) / 0.018)
    gap = np.zeros(int(0.09 * rate))
    clips = [gap]
    for note in reference.notes:
        phase = 2 * np.pi * 440.0 * 2 ** ((note - 69) / 12) * time
        clips.extend((envelope * (0.26 * np.sin(phase) + 0.04 * np.sin(phase * 2)), gap))
    output = BytesIO()
    sf.write(output, np.concatenate(clips), rate, format='WAV', subtype='PCM_16')
    return output.getvalue()


def main():
    parser = argparse.ArgumentParser(description='Import a JSON melody catalog into the app database.')
    parser.add_argument('catalog', type=Path)
    parser.add_argument('--database', type=Path, default=DEFAULT_DB_PATH)
    args = parser.parse_args()
    try:
        references = load_catalog(args.catalog)
        store_references(references, args.database)
    except (OSError, ValueError) as exc:
        parser.exit(1, f'{exc}\n')
    print(f'Imported {len(references)} song references into {args.database}.')


if __name__ == '__main__':
    main()
