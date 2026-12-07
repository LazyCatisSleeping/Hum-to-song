"""Analyze a submitted clip and retrieve matching songs from SQLite."""

from dataclasses import dataclass
import sqlite3

from src.audio_processing import PreparedAudio, prepare_audio
from src.database import DEFAULT_DB_PATH, MIN_REFERENCE_NOTES, SongReference, list_song_references, store_references
from src.melody import PitchTrack, extract_notes, extract_pitch, reduce_noise
from src.recognition import SongMatch, recognize_song


@dataclass(frozen=True)
class AudioAnalysis:
    prepared: PreparedAudio
    denoised_wav: bytes
    pitch: PitchTrack
    notes: tuple[int, ...]
    matches: tuple[SongMatch, ...] | None


def analyze_audio(
    filename: str, content: bytes, demo_references: tuple[SongReference, ...], db_path=DEFAULT_DB_PATH,
) -> AudioAnalysis:
    prepared = prepare_audio(filename, content)
    denoised = reduce_noise(prepared.wav_bytes)
    pitch = extract_pitch(denoised)
    notes = extract_notes(pitch)

    matches = ()
    if len(notes) >= MIN_REFERENCE_NOTES:
        try:
            store_references(demo_references, db_path, overwrite=False)
            references = list_song_references(db_path)
        except sqlite3.Error:
            matches = None
        else:
            matches = recognize_song(notes, references)

    return AudioAnalysis(prepared, denoised, pitch, notes, matches)
