"""Channel research.

Two modes:
  * live  - YouTube Data API v3, when YOUTUBE_API_KEY is set
  * local - a JSON fixture in fixtures/, so the whole pipeline runs offline
"""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass, field
from pathlib import Path

API_ROOT = "https://www.googleapis.com/youtube/v3"
FIXTURE_DIR = Path(__file__).resolve().parent.parent / "fixtures"
DURATION_RE = re.compile(r"P(?:(\d+)D)?T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?")


class ResearchError(RuntimeError):
    """Raised when a channel cannot be read."""


@dataclass
class Video:
    id: str
    title: str
    published: str = ""
    duration_seconds: int = 0
    views: int = 0
    likes: int = 0
    comments: int = 0

    @property
    def minutes(self) -> float:
        return round(self.duration_seconds / 60, 1)


@dataclass
class Channel:
    id: str
    title: str
    handle: str = ""
    description: str = ""
    subscribers: int = 0
    video_count: int = 0
    total_views: int = 0
    country: str = ""
    keywords: list[str] = field(default_factory=list)
    videos: list[Video] = field(default_factory=list)
    source: str = "fixture"

    @property
    def average_minutes(self) -> float:
        if not self.videos:
            return 0.0
        return round(sum(v.minutes for v in self.videos) / len(self.videos), 1)


def parse_channel_ref(ref: str) -> dict[str, str]:
    """Turn a channel URL, @handle or UC... id into YouTube API query params."""
    ref = ref.strip()
    if re.fullmatch(r"UC[\w-]{22}", ref):
        return {"id": ref}

    handle = ""
    if "youtube.com" in ref or ref.startswith("http"):
        url = ref if ref.startswith("http") else "https://" + ref
        parts = [part for part in urllib.parse.urlparse(url).path.split("/") if part]
        if parts:
            if parts[0] == "channel" and len(parts) > 1:
                return {"id": parts[1]}
            if parts[0].startswith("@"):
                handle = parts[0]
            elif parts[0] in ("c", "user") and len(parts) > 1:
                handle = parts[1]
    elif ref.startswith("@"):
        handle = ref

    if handle:
        return {"forHandle": handle if handle.startswith("@") else "@" + handle}
    raise ResearchError(f"could not read a channel from {ref!r} - pass a URL, @handle or UC... id")


VIDEO_ID_RE = re.compile(r"^[\w-]{11}$")


def parse_video_ref(ref: str) -> str:
    """Pull an 11-character video id out of any YouTube video URL, or accept a bare id."""
    ref = ref.strip()
    if VIDEO_ID_RE.match(ref):
        return ref
    url = ref if ref.startswith("http") else "https://" + ref
    parsed = urllib.parse.urlparse(url)
    if parsed.hostname and parsed.hostname.endswith("youtu.be"):
        candidate = parsed.path.strip("/").split("/")[0]
        if VIDEO_ID_RE.match(candidate):
            return candidate
    query = urllib.parse.parse_qs(parsed.query)
    for key in ("v", "video_id"):
        candidate = (query.get(key) or [""])[0]
        if VIDEO_ID_RE.match(candidate):
            return candidate
    parts = [part for part in parsed.path.split("/") if part]
    if (
        len(parts) >= 2
        and parts[0] in ("shorts", "embed", "live")
        and VIDEO_ID_RE.match(parts[1])
    ):
        return parts[1]
    raise ResearchError(f"could not read a video id from {ref!r}")


def parse_duration(text: str) -> int:
    """ISO-8601 duration (PT1H2M3S) to seconds."""
    match = DURATION_RE.fullmatch(text or "")
    if not match:
        return 0
    days, hours, minutes, seconds = (int(part) if part else 0 for part in match.groups())
    return days * 86400 + hours * 3600 + minutes * 60 + seconds


def _get_json(url: str) -> dict:
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:300]
        raise ResearchError(f"YouTube API {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise ResearchError(f"could not reach the YouTube API: {exc.reason}") from exc


def _fetch_live(ref: str, api_key: str, limit: int) -> Channel:
    query = urllib.parse.urlencode(
        {
            **parse_channel_ref(ref),
            "part": "snippet,statistics,contentDetails",
            "key": api_key,
        }
    )
    payload = _get_json(f"{API_ROOT}/channels?{query}")
    items = payload.get("items") or []
    if not items:
        raise ResearchError(f"no channel matched {ref!r}")
    item = items[0]
    snippet = item.get("snippet", {})
    stats = item.get("statistics", {})
    uploads = item.get("contentDetails", {}).get("relatedPlaylists", {}).get("uploads", "")

    channel = Channel(
        id=item.get("id", ""),
        title=snippet.get("title", ""),
        handle=snippet.get("customUrl", ""),
        description=snippet.get("description", ""),
        subscribers=int(stats.get("subscriberCount", 0)),
        video_count=int(stats.get("videoCount", 0)),
        total_views=int(stats.get("viewCount", 0)),
        country=snippet.get("country", ""),
        keywords=[k.strip() for k in snippet.get("tags", []) if k.strip()],
        source="youtube-api",
    )

    if uploads:
        playlist = _get_json(
            f"{API_ROOT}/playlistItems?"
            + urllib.parse.urlencode(
                {"part": "contentDetails", "playlistId": uploads, "maxResults": limit, "key": api_key}
            )
        )
        ids = [
            entry["contentDetails"]["videoId"]
            for entry in playlist.get("items", [])
            if entry.get("contentDetails", {}).get("videoId")
        ]
        if ids:
            details = _get_json(
                f"{API_ROOT}/videos?"
                + urllib.parse.urlencode(
                    {"part": "snippet,statistics,contentDetails", "id": ",".join(ids), "key": api_key}
                )
            )
            for video in details.get("items", []):
                channel.videos.append(
                    Video(
                        id=video.get("id", ""),
                        title=video.get("snippet", {}).get("title", ""),
                        published=video.get("snippet", {}).get("publishedAt", ""),
                        duration_seconds=parse_duration(
                            video.get("contentDetails", {}).get("duration", "")
                        ),
                        views=int(video.get("statistics", {}).get("viewCount", 0)),
                        likes=int(video.get("statistics", {}).get("likeCount", 0)),
                        comments=int(video.get("statistics", {}).get("commentCount", 0)),
                    )
                )
    return channel


def load_fixture(ref: str) -> Channel:
    """Load a saved channel snapshot. Falls back to the bundled sample."""
    direct = Path(ref)
    if direct.suffix.lower() == ".json" and direct.is_file():
        candidates = [direct]
    else:
        slug = re.sub(r"[^a-z0-9]+", "-", ref.lower()).strip("-") or "sample-channel"
        candidates = [FIXTURE_DIR / f"{slug}.json", FIXTURE_DIR / "sample-channel.json"]
    for candidate in candidates:
        if candidate.is_file():
            raw = json.loads(candidate.read_text(encoding="utf-8"))
            channel = Channel(
                id=raw.get("id", ""),
                title=raw.get("title", ""),
                handle=raw.get("handle", ""),
                description=raw.get("description", ""),
                subscribers=int(raw.get("subscribers", 0)),
                video_count=int(raw.get("video_count", 0)),
                total_views=int(raw.get("total_views", 0)),
                country=raw.get("country", ""),
                keywords=list(raw.get("keywords", [])),
                videos=[Video(**video) for video in raw.get("videos", [])],
                source=f"fixture:{candidate.name}",
            )
            return channel
    raise ResearchError(
        "no YOUTUBE_API_KEY set and no fixture found - "
        "export YOUTUBE_API_KEY=... or drop a snapshot in fixtures/"
    )


def fetch_channel(ref: str, api_key: str | None = None, limit: int = 20) -> Channel:
    key = api_key or os.environ.get("YOUTUBE_API_KEY", "")
    if key:
        return _fetch_live(ref, key, limit)
    return load_fixture(ref)


def fetch_video(ref: str, api_key: str | None = None) -> Video:
    """One video's metadata: title, description, length, stats. Never the video file."""
    direct = Path(ref)
    local_file = direct.suffix.lower() == ".json" and direct.is_file()
    video_id = direct.stem if local_file else parse_video_ref(ref)
    key = api_key or os.environ.get("YOUTUBE_API_KEY", "")
    if key:
        payload = _get_json(
            f"{API_ROOT}/videos?"
            + urllib.parse.urlencode(
                {"part": "snippet,statistics,contentDetails", "id": video_id, "key": key}
            )
        )
        items = payload.get("items") or []
        if not items:
            raise ResearchError(f"no video matched {video_id!r}")
        item = items[0]
        return Video(
            id=item.get("id", video_id),
            title=item.get("snippet", {}).get("title", ""),
            published=item.get("snippet", {}).get("publishedAt", ""),
            duration_seconds=parse_duration(item.get("contentDetails", {}).get("duration", "")),
            views=int(item.get("statistics", {}).get("viewCount", 0)),
            likes=int(item.get("statistics", {}).get("likeCount", 0)),
            comments=int(item.get("statistics", {}).get("commentCount", 0)),
        )

    candidates = [direct] if local_file else [
        FIXTURE_DIR / f"{video_id}.json",
        FIXTURE_DIR / "sample-video.json",
    ]
    for candidate in candidates:
        if candidate.is_file():
            raw = json.loads(candidate.read_text(encoding="utf-8"))
            return Video(
                id=raw.get("id", video_id),
                title=raw.get("title", ""),
                published=raw.get("published", ""),
                duration_seconds=int(raw.get("duration_seconds", 0)),
                views=int(raw.get("views", 0)),
                likes=int(raw.get("likes", 0)),
                comments=int(raw.get("comments", 0)),
            )
    raise ResearchError(
        "no YOUTUBE_API_KEY set and no video fixture found - export YOUTUBE_API_KEY=... "
        "or add fixtures/sample-video.json"
    )


def save_channel(channel: Channel, path: str | Path) -> Path:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(asdict(channel), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return out
