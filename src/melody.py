"""Reduce background noise and extract a time-aligned pitch track."""

import csv
from dataclasses import dataclass
from io import BytesIO, StringIO
from itertools import groupby

import librosa
import numpy as np
import soundfile as sf
from scipy.ndimage import median_filter

from src.audio_processing import TARGET_SAMPLE_RATE

HOP_LENGTH = 256
PITCH_FRAME_LENGTH = 2048
MIN_NOTE_SECONDS = 0.08


@dataclass(frozen=True)
class PitchTrack:
    times: tuple[float, ...]
    frequencies: tuple[float | None, ...]

    def csv_bytes(self) -> bytes:
        output = StringIO(newline='')
        writer = csv.writer(output)
        writer.writerow(('time_seconds', 'pitch_hz', 'voiced'))
        for time, pitch in zip(self.times, self.frequencies):
            writer.writerow((f'{time:.4f}', '' if pitch is None else f'{pitch:.2f}', int(pitch is not None)))
        return output.getvalue().encode('utf-8')


def reduce_noise(wav_bytes: bytes) -> bytes:
    """Subtract a stationary noise estimate while retaining narrow tonal peaks."""
    audio, rate = sf.read(BytesIO(wav_bytes), dtype='float32')
    frame_length = 1024
    if len(audio) < frame_length:
        return wav_bytes

    spectrum = librosa.stft(audio, n_fft=frame_length, hop_length=HOP_LENGTH)
    power = np.abs(spectrum) ** 2
    floor = np.quantile(power, 0.2, axis=1)
    # The sustained hum should not itself become the noise estimate.
    floor = np.minimum(floor, median_filter(floor, size=9))
    gain = np.sqrt(np.maximum(0.16 ** 2, 1 - 1.5 * floor[:, None] / np.maximum(power, 1e-12)))
    filtered = librosa.istft(spectrum * gain, hop_length=HOP_LENGTH, length=len(audio))

    output = BytesIO()
    sf.write(output, np.clip(filtered, -1, 1), rate, format='WAV', subtype='PCM_16')
    return output.getvalue()


def extract_pitch(wav_bytes: bytes) -> PitchTrack:
    """Use pYIN and mark silence or unvoiced frames with an empty frequency."""
    audio, rate = sf.read(BytesIO(wav_bytes), dtype='float32')
    if len(audio) < PITCH_FRAME_LENGTH:
        return PitchTrack((0.0,), (None,))

    pitches, voiced, _ = librosa.pyin(
        audio,
        fmin=65.0,
        fmax=1000.0,
        sr=rate,
        frame_length=PITCH_FRAME_LENGTH,
        hop_length=HOP_LENGTH,
        resolution=0.2,
    )
    rms = librosa.feature.rms(y=audio, frame_length=PITCH_FRAME_LENGTH, hop_length=HOP_LENGTH)[0]
    voiced &= (rms > max(1e-4, float(np.max(rms)) * 0.03)) & np.isfinite(pitches)
    times = librosa.frames_to_time(np.arange(len(pitches)), sr=rate, hop_length=HOP_LENGTH)
    return PitchTrack(tuple(map(float, times)), tuple(float(p) if v else None for p, v in zip(pitches, voiced)))


def extract_notes(track: PitchTrack) -> tuple[int, ...]:
    """Keep sustained MIDI notes and discard brief pitch jumps between them."""
    min_frames = int(np.ceil(MIN_NOTE_SECONDS * TARGET_SAMPLE_RATE / HOP_LENGTH))
    notes = []
    for voiced, frames in groupby(track.frequencies, key=lambda pitch: pitch is not None):
        if not voiced:
            continue
        frequencies = np.fromiter(frames, dtype=float)
        midi = np.rint(librosa.hz_to_midi(frequencies)).astype(int)
        smoothed = median_filter(midi, size=5, mode='nearest')
        section = []
        for pitch, run in groupby(smoothed):
            if sum(1 for _ in run) >= min_frames and (not section or section[-1] != pitch):
                section.append(int(pitch))
        notes.extend(section)
    return tuple(notes)
