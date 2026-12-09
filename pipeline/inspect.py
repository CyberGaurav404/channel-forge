"""Read a video you own: frames, colour, and (optionally) what a vision model sees.

This is the frame-level pass. It runs on a local file only - from `ingest` with a recorded
right, or a file you already had.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .media import MediaError, extract_frames, length
from .vision import Shot, contact_sheet, local_metrics, vision_prompt


class InspectError(RuntimeError):
    """Raised when a video cannot be read."""


@dataclass
class VideoRead:
    path: Path
    seconds: float | None
    every: float
    frames: list[Path] = field(default_factory=list)
    shots: list[Shot] = field(default_factory=list)
    sheet: Path | None = None
    notes: list[str] = field(default_factory=list)


def read_video(
    video: str | Path,
    outdir: str | Path,
    every: float = 5.0,
    width: int = 1280,
    limit: int = 60,
) -> VideoRead:
    source = Path(video)
    if not source.is_file():
        raise InspectError(f"video not found: {source}")
    folder = Path(outdir)
    try:
        frames = extract_frames(source, folder / "frames", every=every, width=width, limit=limit)
    except MediaError as exc:
        raise InspectError(str(exc)) from exc

    read = VideoRead(path=source, seconds=length(source), every=every, frames=frames)
    for index, frame in enumerate(frames):
        stamp = round(index * every, 1)
        read.shots.append(
            Shot(label=f"{int(stamp // 60)}:{stamp % 60:04.1f}", path=frame, metrics=local_metrics(frame))
        )
    read.sheet = contact_sheet(
        [shot.path for shot in read.shots],
        folder / "contact-sheet.jpg",
        [str(index) for index in range(1, len(read.shots) + 1)],
    )
    return read


def model_reads(read: VideoRead) -> bool:
    """Fill each shot's read through the configured vision model. False when unavailable."""
    from .writer import LLMError, complete_with_image, vision_configured

    if not vision_configured():
        return False
    for shot in read.shots:
        try:
            shot.read = complete_with_image(vision_prompt("frame"), shot.path)
        except LLMError:
            return False
    return True


def render(read: VideoRead, model_used: bool = False) -> str:
    minutes = f"{read.seconds / 60:.1f} min" if read.seconds else "unknown length"
    lines = [
        f"# Video read — {read.path.name}",
        "",
        f"- Length: {minutes}",
        f"- Frames sampled: {len(read.frames)} every {read.every:g} s",
        f"- Contact sheet: `{read.sheet.name if read.sheet else 'none'}`",
        "",
        "| # | At | Brightness | Contrast | Saturation | Detail | Top colour |",
        "|---|----|-----------|----------|------------|--------|------------|",
    ]
    for index, shot in enumerate(read.shots, start=1):
        metrics = shot.metrics
        lines.append(
            f"| {index} | {shot.label} | {metrics.brightness} | {metrics.contrast} "
            f"| {metrics.saturation} | {metrics.detail} | {metrics.top_colour} |"
        )

    if read.shots:
        brightness = [shot.metrics.brightness for shot in read.shots]
        half = max(len(brightness) // 2, 1)
        early = sum(brightness[:half]) / half
        late = sum(brightness[-half:]) / half
        trend = "gets brighter" if late - early > 8 else "gets darker" if early - late > 8 else "stays level"
        lines += [
            "",
            "## Reading",
            "",
            f"- Average brightness {round(sum(brightness) / len(brightness), 1)}/255; the video {trend} over time.",
            f"- Average contrast {round(sum(shot.metrics.contrast for shot in read.shots) / len(read.shots), 1)}/255.",
            f"- Distinct looks: {len({shot.metrics.top_colour for shot in read.shots})} dominant colours across "
            f"{len(read.shots)} frames.",
            "- This is colour and layout, not meaning. Meaning needs the transcript or a vision model.",
        ]

    lines += ["", "## Frame by frame", ""]
    for index, shot in enumerate(read.shots, start=1):
        lines += [f"### {index}. {shot.label}", "", f"- `{shot.path.name}` · {shot.metrics.line()}", ""]
        if shot.read:
            lines += ["**Read:**", "", shot.read, ""]
        elif not model_used:
            lines += ["_No vision model configured — metrics only._", ""]
    return "\n".join(lines)
