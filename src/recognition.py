"""Find and rank reference songs by transposition-invariant melody similarity."""

from dataclasses import dataclass

from src.database import MIN_REFERENCE_NOTES, SongReference

MIN_SCORE = 0.70
MAX_RESULTS = 5


@dataclass(frozen=True)
class SongMatch:
    reference: SongReference
    score: float


def pitch_intervals(notes: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(next_note - note for note, next_note in zip(notes, notes[1:]))


def melody_similarity(query: tuple[int, ...], reference: tuple[int, ...]) -> float:
    """Align the query to any section of a song, allowing skipped or extra notes."""
    if not query or not reference:
        return 0.0
    previous = [0.0] * (len(reference) + 1)
    for index, query_interval in enumerate(query, start=1):
        current = [float(index)]
        for position, recorded_interval in enumerate(reference, start=1):
            substitution = min(abs(query_interval - recorded_interval) / 2, 1.0)
            current.append(min(
                previous[position] + 1,
                current[position - 1] + 1,
                previous[position - 1] + substitution,
            ))
        previous = current
    return 1.0 - min(previous) / len(query)


def recognize_song(notes: tuple[int, ...], references: tuple[SongReference, ...]) -> tuple[SongMatch, ...]:
    if len(notes) < MIN_REFERENCE_NOTES:
        return ()

    query = pitch_intervals(notes)
    matches = []
    for reference in references:
        candidate = pitch_intervals(reference.notes)
        # A close match can differ by a semitone or omit a few query intervals.
        nearby = {interval + delta for interval in candidate for delta in (-1, 0, 1)}
        if min(len(candidate), sum(interval in nearby for interval in query)) < MIN_SCORE * len(query):
            continue
        score = melody_similarity(query, candidate)
        if score >= MIN_SCORE:
            matches.append(SongMatch(reference, score))

    matches.sort(key=lambda match: (-match.score, match.reference.title.casefold(), match.reference.key))
    return tuple(matches[:MAX_RESULTS])
