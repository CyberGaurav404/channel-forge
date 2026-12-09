"""Turn a script into timed SRT captions."""

from __future__ import annotations

import re
from pathlib import Path

from .transcript import Cue, render_srt, write_srt

MAX_CHARS = 84          # two lines of ~42 characters
WORDS_PER_MINUTE = 150
MIN_CUE_SECONDS = 1.0
SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")


def split_sentences(text: str) -> list[str]:
    return [part.strip() for part in SENTENCE_SPLIT.split(text.strip()) if part.strip()]


def chunk_text(text: str, max_chars: int = MAX_CHARS) -> list[str]:
    """Cut text into caption-sized chunks, preferring sentence boundaries."""
    chunks: list[str] = []
    for sentence in split_sentences(text):
        while len(sentence) > max_chars:
            cut = sentence.rfind(" ", 0, max_chars)
            if cut < max_chars // 2:
                cut = max_chars
            chunks.append(sentence[:cut].strip())
            sentence = sentence[cut:].strip()
        if sentence:
            chunks.append(sentence)

    merged: list[str] = []
    for chunk in chunks:
        if merged and len(merged[-1]) + 1 + len(chunk) <= max_chars:
            merged[-1] = f"{merged[-1]} {chunk}"
        else:
            merged.append(chunk)
    return merged


def script_to_cues(
    script: str,
    words_per_minute: int = WORDS_PER_MINUTE,
    max_chars: int = MAX_CHARS,
) -> list[Cue]:
    cues: list[Cue] = []
    cursor = 0.0
    for chunk in chunk_text(script, max_chars=max_chars):
        spoken = len(chunk.split()) / words_per_minute * 60
        duration = max(spoken, MIN_CUE_SECONDS)
        cues.append(Cue(start=round(cursor, 3), end=round(cursor + duration, 3), text=chunk))
        cursor += duration
    return cues


def script_to_srt(script: str, words_per_minute: int = WORDS_PER_MINUTE) -> str:
    return render_srt(script_to_cues(script, words_per_minute=words_per_minute))


def caption_file(script_path: str | Path, out_path: str | Path, words_per_minute: int = WORDS_PER_MINUTE) -> Path:
    source = Path(script_path)
    if not source.is_file():
        raise FileNotFoundError(f"script not found: {source}")
    script = " ".join(source.read_text(encoding="utf-8").split())
    return write_srt(script_to_cues(script, words_per_minute=words_per_minute), out_path)
