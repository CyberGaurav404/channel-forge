"""Bring one video in, with a rights record.

yt-dlp does the fetching. It is deliberately narrow:

* **one video at a time** - a channel or playlist URL is refused, so this cannot be used to
  pull someone's catalogue;
* **the caller must state a right** - own work, licensed, Creative Commons, public domain, or
  written permission - and that statement is written to `rights.json` next to the file;
* **no bypass flags** - no cookies, no geo tricks, no DRM paths.

If the rights are not yours to give, the answer is the transcript you already have and the
public thumbnails, not a download.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

RIGHTS = ("own", "licensed", "creative-commons", "public-domain", "permission")
STANDARD_LICENSE = "Standard YouTube License"


class IngestError(RuntimeError):
    """Raised when a download is refused, unavailable or fails."""


@dataclass
class IngestResult:
    url: str
    video: Path | None
    subtitle: Path | None
    thumbnail: Path | None
    info: dict = field(default_factory=dict)
    rights: dict = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)


def ytdlp_available() -> str | None:
    """Return the yt-dlp version, or None when it is not installed."""
    if not shutil.which("yt-dlp") and not _module_available():
        return None
    try:
        completed = subprocess.run(
            [sys.executable, "-m", "yt_dlp", "--version"], capture_output=True, text=True, timeout=60
        )
    except (subprocess.SubprocessError, OSError):
        return None
    if completed.returncode != 0:
        return None
    return completed.stdout.strip()


def _module_available() -> bool:
    try:
        import yt_dlp  # noqa: F401
    except ImportError:
        return False
    return True


def classify(url: str) -> str:
    """`video`, `playlist` or `channel` - only the first is allowed."""
    parsed = urlparse(url if url.startswith("http") else "https://" + url)
    path = parsed.path.lower()
    query = parsed.query.lower()
    if "list=" in query:
        return "playlist"
    if "/playlist" in path:
        return "playlist"
    if path.startswith(("/@", "/channel/", "/c/", "/user/")):
        return "channel"
    if path.rstrip("/") in ("", "/feed"):
        return "channel"
    return "video"


def check_url(url: str) -> None:
    kind = classify(url)
    if kind == "video":
        return
    raise IngestError(
        f"that link is a {kind}. This tool takes one video at a time - open a single video, "
        "or use `research` for channel-level metadata (no download needed)."
    )


def check_rights(rights: str) -> str:
    value = (rights or "").strip().lower()
    if value in RIGHTS:
        return value
    raise IngestError(
        "state the right you have to this video, one of: " + ", ".join(RIGHTS) +
        ". Without it there is no download - use a transcript you already have, or the "
        "public metadata and thumbnails."
    )


def _base_command() -> list[str]:
    return [sys.executable, "-m", "yt_dlp", "--no-playlist", "--no-warnings"]


def probe(url: str, timeout: int = 120) -> dict:
    """Metadata only - no media is fetched."""
    check_url(url)
    if ytdlp_available() is None:
        raise IngestError("yt-dlp is not installed - `pip install yt-dlp`")
    completed = subprocess.run(
        _base_command() + ["--skip-download", "--dump-single-json", url],
        capture_output=True, text=True, timeout=timeout,
    )
    if completed.returncode != 0:
        raise IngestError(f"yt-dlp could not read {url}: {completed.stderr.strip()[-300:]}")
    try:
        raw = json.loads(completed.stdout)
    except json.JSONDecodeError as exc:
        raise IngestError(f"unexpected yt-dlp output: {completed.stdout[:200]}") from exc
    return {
        "id": raw.get("id", ""),
        "title": raw.get("title", ""),
        "duration_seconds": int(raw.get("duration") or 0),
        "license": raw.get("license") or STANDARD_LICENSE,
        "uploader": raw.get("uploader", ""),
        "upload_date": raw.get("upload_date", ""),
        "view_count": raw.get("view_count") or 0,
        "description": raw.get("description", ""),
        "tags": raw.get("tags") or [],
    }


def ingest(
    url: str,
    outdir: str | Path,
    rights: str,
    note: str = "",
    want_subs: bool = True,
    timeout: int = 1800,
) -> IngestResult:
    """Download one video (plus subtitles and thumbnail) with a written rights record."""
    check_url(url)
    right = check_rights(rights)
    if ytdlp_available() is None:
        raise IngestError("yt-dlp is not installed - `pip install yt-dlp`")

    folder = Path(outdir)
    folder.mkdir(parents=True, exist_ok=True)
    command = _base_command() + [
        "-f", "bv*+ba/b",
        "--merge-output-format", "mp4",
        "--write-info-json",
        "--write-thumbnail",
        "--convert-thumbnails", "jpg",
    ]
    if want_subs:
        command += ["--write-subs", "--write-auto-subs", "--sub-langs", "en.*,hi.*", "--convert-subs", "srt"]
    command += ["-o", str(folder / "%(id)s.%(ext)s"), url]

    completed = subprocess.run(command, capture_output=True, text=True, timeout=timeout)
    if completed.returncode != 0:
        raise IngestError(f"yt-dlp failed: {completed.stderr.strip()[-400:]}")

    videos = sorted(folder.glob("*.mp4")) + sorted(folder.glob("*.mkv")) + sorted(folder.glob("*.webm"))
    video = videos[0] if videos else None
    if video is None:
        raise IngestError("yt-dlp reported success but no video file appeared")

    stem = video.stem
    subtitle = next(iter(sorted(folder.glob(f"{stem}*.srt"))), None)
    thumbnail = next(iter(sorted(folder.glob(f"{stem}*.jpg"))), None)
    info_path = folder / f"{stem}.info.json"
    info = json.loads(info_path.read_text(encoding="utf-8")) if info_path.is_file() else {}

    warnings: list[str] = []
    license_field = (info.get("license") or STANDARD_LICENSE)
    if right == "creative-commons" and license_field == STANDARD_LICENSE:
        warnings.append(
            "the video reports the Standard YouTube License, not Creative Commons - "
            "check the right you stated before using the footage"
        )
    if right in ("licensed", "permission") and not note:
        warnings.append("no note recorded for a licensed or permission-based download")

    record = {
        "url": url,
        "right": right,
        "note": note,
        "claimed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "file": video.name,
        "reported_license": license_field,
        "uploader": info.get("uploader", ""),
        "title": info.get("title", ""),
        "warnings": warnings,
    }
    (folder / "rights.json").write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    return IngestResult(
        url=url, video=video, subtitle=subtitle, thumbnail=thumbnail,
        info=info, rights=record, warnings=warnings,
    )


def render_result(result: IngestResult) -> str:
    lines = ["# Ingested", ""]
    lines.append(f"- File: `{result.video.name if result.video else 'none'}`")
    lines.append(f"- Title: {result.info.get('title', '')}")
    lines.append(f"- Right claimed: {result.rights.get('right', '')}")
    lines.append(f"- Licence reported by the source: {result.rights.get('reported_license', '')}")
    if result.subtitle:
        lines.append(f"- Subtitles: `{result.subtitle.name}`")
    if result.thumbnail:
        lines.append(f"- Thumbnail: `{result.thumbnail.name}`")
    lines.append("- Rights record: `rights.json`")
    if result.warnings:
        lines += ["", "## Warnings", ""] + [f"- {warning}" for warning in result.warnings]
    lines += ["", "Next: `inspect --video <file>` to read frames, or `analyze --transcript <file>`."]
    return "\n".join(lines)
