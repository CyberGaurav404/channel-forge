"""ffmpeg/ffprobe discovery and the small set of media operations we need."""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path


class MediaError(RuntimeError):
    """Raised when ffmpeg is missing or a media command fails."""


def ffmpeg_path() -> str:
    """System ffmpeg, else the binary shipped by `imageio-ffmpeg`."""
    found = shutil.which("ffmpeg")
    if found:
        return found
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception as exc:  # noqa: BLE001 - any import/runtime failure means "no ffmpeg"
        raise MediaError(
            "ffmpeg not found - install ffmpeg, or `pip install imageio-ffmpeg` for a bundled build"
        ) from exc


def ffprobe_path() -> str | None:
    return shutil.which("ffprobe")


def run(command: list[str], cwd: str | Path | None = None) -> str:
    """Run a media command, return stdout, raise with the tail of stderr on failure."""
    completed = subprocess.run(
        command, cwd=str(cwd) if cwd else None, capture_output=True, text=True
    )
    if completed.returncode != 0:
        raise MediaError(f"{command[0]} failed: {completed.stderr.strip()[-400:]}")
    return completed.stdout


def duration(path: str | Path) -> float | None:
    """Length in seconds, via ffprobe when it exists."""
    probe = ffprobe_path()
    if not probe:
        return None
    try:
        output = run(
            [
                probe, "-v", "error", "-show_entries", "format=duration",
                "-of", "default=nw=1:nk=1", str(path),
            ]
        )
    except MediaError:
        return None
    try:
        return round(float(output.strip()), 2)
    except ValueError:
        return None


def duration_from_ffmpeg(path: str | Path) -> float | None:
    """ffmpeg prints `Duration: HH:MM:SS.ss` on stderr - use it when ffprobe is absent."""
    try:
        completed = subprocess.run(
            [ffmpeg_path(), "-i", str(path)], capture_output=True, text=True
        )
    except (MediaError, OSError):
        return None
    match = re.search(r"Duration:\s*(\d+):(\d{2}):(\d{2}\.?\d*)", completed.stderr)
    if not match:
        return None
    hours, minutes, seconds = match.groups()
    return round(int(hours) * 3600 + int(minutes) * 60 + float(seconds), 2)


def length(path: str | Path) -> float | None:
    """Best available length: ffprobe, then ffmpeg's own report."""
    return duration(path) or duration_from_ffmpeg(path)


def extract_frames(
    video: str | Path,
    outdir: str | Path,
    every: float = 5.0,
    width: int = 1280,
    limit: int = 60,
) -> list[Path]:
    """One frame every `every` seconds, scaled to `width`."""
    source = Path(video)
    if not source.is_file():
        raise MediaError(f"video not found: {source}")
    folder = Path(outdir)
    folder.mkdir(parents=True, exist_ok=True)
    pattern = folder / "frame-%03d.jpg"
    for stale in folder.glob("frame-*.jpg"):
        stale.unlink()

    run(
        [
            ffmpeg_path(), "-y", "-i", str(source),
            "-vf", f"fps=1/{every},scale={width}:-2",
            "-frames:v", str(limit),
            "-q:v", "3", str(pattern),
        ]
    )
    frames = sorted(folder.glob("frame-*.jpg"))
    if not frames:
        raise MediaError(f"no frames extracted from {source} (is it a video?)")
    return frames


def make_video_from_images(
    images: list[Path], output: str | Path, seconds_each: float = 2.0, size: str = "1280x720"
) -> Path:
    """Tiny helper used by the tests and by smoke checks."""
    if not images:
        raise MediaError("no images given")
    folder = Path(output).parent
    folder.mkdir(parents=True, exist_ok=True)
    listing = folder / "smoke-images.txt"
    rows = []
    for image in images:
        rows += [f"file '{Path(image).resolve().as_posix()}'", f"duration {seconds_each}"]
    rows.append(f"file '{Path(images[-1]).resolve().as_posix()}'")
    listing.write_text("\n".join(rows) + "\n", encoding="utf-8")
    run(
        [
            ffmpeg_path(), "-y", "-f", "concat", "-safe", "0", "-i", str(listing),
            "-vf", f"scale={size},format=yuv420p", "-r", "25",
            "-c:v", "libx264", "-preset", "ultrafast", str(output),
        ]
    )
    return Path(output)
