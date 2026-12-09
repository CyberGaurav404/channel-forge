"""Build the edit: stills + voiceover + captions into one ffmpeg command.

The command is generated here and run by the agent on a machine with ffmpeg, so this
module is useful even where ffmpeg is not installed: `--print` shows exactly what will run.
"""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path

IMAGE_SUFFIXES = (".jpg", ".jpeg", ".png", ".webp")
FPS = 30
SIZE = (1920, 1080)


class AssembleError(RuntimeError):
    """Raised when the inputs cannot make a video."""


@dataclass(frozen=True)
class Timeline:
    images: list[Path]
    seconds_each: float
    total_seconds: float

    def lines(self) -> list[str]:
        """One line per still for ffmpeg's concat demuxer."""
        rows = []
        for image in self.images:
            rows.append(f"file '{image.resolve().as_posix()}'")
            rows.append(f"duration {self.seconds_each:.3f}")
        rows.append(f"file '{self.images[-1].resolve().as_posix()}'")
        return rows


def build_timeline(images: list[Path], audio_seconds: float | None = None) -> Timeline:
    if not images:
        raise AssembleError("no images to assemble")
    for image in images:
        if not image.is_file():
            raise AssembleError(f"missing image: {image}")
    total = audio_seconds if audio_seconds else len(images) * 4.0
    return Timeline(
        images=images,
        seconds_each=round(total / len(images), 3),
        total_seconds=round(total, 3),
    )


def collect_images(folder: str | Path) -> list[Path]:
    root = Path(folder)
    if not root.is_dir():
        raise AssembleError(f"images folder not found: {root}")
    images = sorted(p for p in root.iterdir() if p.suffix.lower() in IMAGE_SUFFIXES)
    if not images:
        raise AssembleError(f"no images in {root}")
    return images


def ffmpeg_command(
    timeline: Timeline,
    audio: Path | None,
    output: Path,
    subtitles: Path | None = None,
) -> list[str]:
    filters = [
        f"scale={SIZE[0]}:{SIZE[1]}:force_original_aspect_ratio=decrease",
        f"pad={SIZE[0]}:{SIZE[1]}:(ow-iw)/2:(oh-ih)/2",
        f"fps={FPS}",
    ]
    if subtitles:
        escaped = subtitles.resolve().as_posix().replace(":", r"\:")
        filters.append(f"subtitles='{escaped}'")

    command = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "timeline.txt"]
    if audio:
        command += ["-i", str(audio)]
    else:
        command += ["-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000"]
    command += [
        "-vf", ",".join(filters),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-shortest",
        str(output),
    ]
    return command


def render(
    images_folder: str | Path,
    output: str | Path,
    audio: str | Path | None = None,
    subtitles: str | Path | None = None,
    audio_seconds: float | None = None,
) -> tuple[list[str], Path]:
    """Write timeline.txt next to the output and return the command that makes the video."""
    images = collect_images(images_folder)
    timeline = build_timeline(images, audio_seconds=audio_seconds)
    target = Path(output)
    target.parent.mkdir(parents=True, exist_ok=True)
    (target.parent / "timeline.txt").write_text("\n".join(timeline.lines()) + "\n", encoding="utf-8")
    command = ffmpeg_command(
        timeline,
        Path(audio) if audio else None,
        target,
        Path(subtitles) if subtitles else None,
    )
    return command, target


def run(command: list[str], cwd: str | Path | None = None) -> None:
    """Run the generated command, using whichever ffmpeg we can find."""
    from .media import MediaError, ffmpeg_path

    try:
        binary = ffmpeg_path()
    except MediaError as exc:
        raise AssembleError(str(exc)) from exc
    command = [binary] + command[1:]
    completed = subprocess.run(command, cwd=str(cwd) if cwd else None, capture_output=True, text=True)
    if completed.returncode != 0:
        raise AssembleError(f"ffmpeg failed: {completed.stderr.strip()[-400:]}")
