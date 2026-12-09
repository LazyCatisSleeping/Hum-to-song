"""Select recorded, uploaded, or demo audio in Streamlit."""
from dataclasses import dataclass

import streamlit as st

from src.catalog import synthesize_demo
from src.database import SongReference


@dataclass(frozen=True)
class SelectedAudio:
    filename: str
    content: bytes


def choose_audio(labels: dict[str, str], demos: tuple[SongReference, ...]) -> tuple[str, SelectedAudio | None]:
    """Return the selected source and its current clip, if available."""
    # Stable internal values allow switching languages without switching workflows.
    choice = st.radio(
        labels["source"],
        ["record", "upload", "demo"],
        format_func=lambda item: labels[item],
        horizontal=True,
        key="audio_source",
    )
    if choice == "record":
        selected = st.audio_input(labels["record"], key="audio_recorder")
        filename = "recording.wav"
    elif choice == "upload":
        selected = st.file_uploader(
            labels["upload"], type=["wav", "flac", "ogg"], key="audio_uploader"
        )
        filename = selected.name if selected is not None else ""
    else:
        demo = st.selectbox(labels["choose_demo"], demos, format_func=lambda item: item.title, key="demo_song")
        return choice, SelectedAudio("demo.wav", synthesize_demo(demo))
    if selected is None:
        return choice, None
    return choice, SelectedAudio(filename=filename, content=selected.getvalue())
