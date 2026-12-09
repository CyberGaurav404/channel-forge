"""Read and write subtitle files: SRT, VTT, and simple JSON."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

TIMESTAMP_RE = re.compile(
    r"(?:(\d+):)?(\d{1,2}):(\d{2})[,.](\d{1,3})\s*-->\s*(?:(\d+):)?(\d{1,2}):(\d{2})[,.](\d{1,3})"
)
TAG_RE = re.compile(r"<[^>]+>")


class TranscriptError(ValueError):
    """Raised when a subtitle file cannot be read."""


@dataclass(frozen=True)
class Cue:
    start: float
    end: float
    text: str

    @property
    def seconds(self) -> float:
        return round(max(self.end - self.start, 0.0), 2)

    @property
    def words(self) -> int:
        return len(self.text.split())


def _to_seconds(hours: str | None, minutes: str, seconds: str, millis: str) -> float:
    return (
        int(hours or 0) * 3600
        + int(minutes) * 60
        + int(seconds)
        + int(millis.ljust(3, "0")) / 1000
    )


def clean_text(text: str) -> str:
    return " ".join(TAG_RE.sub("", text).split())


def parse_subtitles(text: str) -> list[Cue]:
    """Parse SRT or VTT content into cues."""
    cues: list[Cue] = []
    blocks = re.split(r"\n\s*\n", text.replace("\r\n", "\n").replace("\r", "\n").strip())
    for block in blocks:
        lines = [line for line in block.split("\n") if line.strip()]
        if not lines:
            continue
        stamp_index = next((i for i, line in enumerate(lines) if "-->" in line), None)
        if stamp_index is None:
            continue
        match = TIMESTAMP_RE.search(lines[stamp_index])
        if not match:
            continue
        start = _to_seconds(*match.groups()[:4])
        end = _to_seconds(*match.groups()[4:])
        body = clean_text(" ".join(lines[stamp_index + 1 :]))
        if body:
            cues.append(Cue(start=start, end=max(end, start), text=body))
    return cues


def parse_json_transcript(text: str) -> list[Cue]:
    """Accept [{"start": 1.2, "end": 3.4, "text": "..."}] or YouTube json3 events."""
    payload = json.loads(text)
    cues: list[Cue] = []
    if isinstance(payload, list):
        for entry in payload:
            cues.append(
                Cue(
                    start=float(entry.get("start", 0)),
                    end=float(entry.get("end", entry.get("start", 0))),
                    text=clean_text(str(entry.get("text", ""))),
                )
            )
    elif isinstance(payload, dict):
        for event in payload.get("events", []):
            segments = event.get("segs") or []
            body = clean_text("".join(seg.get("utf8", "") for seg in segments))
            start = float(event.get("tStartMs", 0)) / 1000
            end = start + float(event.get("dDurationMs", 0)) / 1000
            if body:
                cues.append(Cue(start=start, end=end, text=body))
    return [cue for cue in cues if cue.text]


def load_transcript(path: str | Path) -> list[Cue]:
    source = Path(path)
    if not source.is_file():
        raise TranscriptError(f"transcript not found: {source}")
    text = source.read_text(encoding="utf-8", errors="replace")
    if source.suffix.lower() == ".json":
        cues = parse_json_transcript(text)
    else:
        cues = parse_subtitles(text)
    if not cues:
        raise TranscriptError(f"{source}: no cues found - is this a subtitle file?")
    return cues


def format_timestamp(seconds: float, separator: str = ",") -> str:
    milliseconds = int(round(max(seconds, 0) * 1000))
    hours, remainder = divmod(milliseconds, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    secs, millis = divmod(remainder, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}{separator}{millis:03d}"


def render_srt(cues: list[Cue]) -> str:
    blocks = [
        f"{index}\n{format_timestamp(cue.start)} --> {format_timestamp(cue.end)}\n{cue.text}"
        for index, cue in enumerate(cues, start=1)
    ]
    return "\n\n".join(blocks) + "\n"


def write_srt(cues: list[Cue], path: str | Path) -> Path:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render_srt(cues), encoding="utf-8")
    return out


def full_text(cues: list[Cue]) -> str:
    return " ".join(cue.text for cue in cues)
