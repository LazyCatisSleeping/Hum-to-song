"""SQLite song catalog helpers for the Hum-to-Song project."""

from dataclasses import dataclass
import json
import sqlite3
from pathlib import Path

DEFAULT_DB_PATH = Path('songs.db')
MIN_REFERENCE_NOTES = 4
MAX_REFERENCE_NOTES = 256


@dataclass(frozen=True)
class SongReference:
    key: str
    title: str
    artist: str
    notes: tuple[int, ...]
    source: str | None = None


def create_database(db_path=DEFAULT_DB_PATH):
    """Create the song catalog and melody table, including for Sprint 2 databases."""
    with sqlite3.connect(db_path) as connection:
        connection.execute('''
            CREATE TABLE IF NOT EXISTS songs (
                song_id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                artist TEXT NOT NULL,
                source TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        connection.execute('''
            CREATE TABLE IF NOT EXISTS song_melodies (
                song_id INTEGER PRIMARY KEY REFERENCES songs(song_id),
                reference_key TEXT NOT NULL UNIQUE,
                midi_notes TEXT NOT NULL
            )
        ''')


def add_song(title, artist, source=None, db_path=DEFAULT_DB_PATH):
    """Insert a song and return its numeric ID."""
    if not title or not title.strip() or not artist or not artist.strip():
        raise ValueError('Title and artist are required.')
    create_database(db_path)
    with sqlite3.connect(db_path) as connection:
        cursor = connection.execute(
            'INSERT INTO songs (title, artist, source) VALUES (?, ?, ?)',
            (title.strip(), artist.strip(), source),
        )
        return cursor.lastrowid


def get_song(song_id, db_path=DEFAULT_DB_PATH):
    """Return one song as a dictionary, or None when not found."""
    create_database(db_path)
    with sqlite3.connect(db_path) as connection:
        connection.row_factory = sqlite3.Row
        row = connection.execute(
            'SELECT song_id, title, artist, source, created_at FROM songs WHERE song_id = ?',
            (song_id,),
        ).fetchone()
        return dict(row) if row else None


def list_songs(db_path=DEFAULT_DB_PATH):
    """Return all songs ordered by their IDs."""
    create_database(db_path)
    with sqlite3.connect(db_path) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            'SELECT song_id, title, artist, source, created_at FROM songs ORDER BY song_id'
        ).fetchall()
        return [dict(row) for row in rows]


def store_references(references, db_path=DEFAULT_DB_PATH, *, overwrite=True):
    """Import reference melodies atomically, updating the same song on reimport."""
    create_database(db_path)
    with sqlite3.connect(db_path) as connection:
        connection.execute('BEGIN IMMEDIATE')
        for reference in references:
            row = connection.execute(
                'SELECT song_id FROM song_melodies WHERE reference_key = ?', (reference.key,)
            ).fetchone()
            metadata = (reference.title, reference.artist, reference.source)
            notes = json.dumps(reference.notes)
            if row is None:
                cursor = connection.execute('INSERT INTO songs (title, artist, source) VALUES (?, ?, ?)', metadata)
                connection.execute(
                    'INSERT INTO song_melodies (song_id, reference_key, midi_notes) VALUES (?, ?, ?)',
                    (cursor.lastrowid, reference.key, notes),
                )
            elif overwrite:
                song_id = row[0]
                connection.execute('UPDATE songs SET title = ?, artist = ?, source = ? WHERE song_id = ?', (*metadata, song_id))
                connection.execute('UPDATE song_melodies SET midi_notes = ? WHERE song_id = ?', (notes, song_id))


def list_song_references(db_path=DEFAULT_DB_PATH) -> tuple[SongReference, ...]:
    """Return the songs that have a reference melody available for matching."""
    create_database(db_path)
    with sqlite3.connect(db_path) as connection:
        rows = connection.execute('''
            SELECT reference_key, title, artist, midi_notes, source
            FROM songs JOIN song_melodies USING (song_id)
            ORDER BY song_id
        ''').fetchall()
    return tuple(SongReference(key, title, artist, tuple(json.loads(notes)), source) for key, title, artist, notes, source in rows)
