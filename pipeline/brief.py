"""Load and validate a channel brief from YAML."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

REQUIRED_KEYS = ("name", "format", "audience", "episode")
WORDS_PER_MINUTE = 140


class BriefError(ValueError):
    """Raised when a channel brief is missing or malformed."""


def _normalise_segment(item: object) -> str:
    """Accept a plain string, or a {"Name": "detail"} mapping, as one segment."""
    if isinstance(item, dict):
        return "; ".join(f"{key} — {value}" for key, value in item.items())
    return str(item)


@dataclass(frozen=True)
class Episode:
    target_minutes: int
    segments: tuple[str, ...]
    cta: str = ""


@dataclass(frozen=True)
class Brief:
    name: str
    tagline: str
    format: str
    audience: str
    language: str
    tone: tuple[str, ...]
    constraints: tuple[str, ...]
    episode: Episode
    path: Path

    @property
    def words_per_segment(self) -> int:
        total = self.episode.target_minutes * WORDS_PER_MINUTE
        return total // len(self.episode.segments)


def load_brief(path: str | Path) -> Brief:
    """Read a YAML brief and return a validated Brief."""
    brief_path = Path(path)
    if not brief_path.is_file():
        raise BriefError(f"brief not found: {brief_path}")

    try:
        raw = yaml.safe_load(brief_path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise BriefError(f"{brief_path}: invalid YAML: {exc}") from exc

    if not isinstance(raw, dict):
        raise BriefError(f"{brief_path}: expected a mapping at the top level")

    missing = [key for key in REQUIRED_KEYS if not raw.get(key)]
    if missing:
        raise BriefError(f"{brief_path}: missing required keys: {', '.join(missing)}")

    episode_raw = raw["episode"]
    if not isinstance(episode_raw, dict):
        raise BriefError(f"{brief_path}: 'episode' must be a mapping")

    segments = episode_raw.get("segments")
    if not isinstance(segments, list) or not segments:
        raise BriefError(f"{brief_path}: 'episode.segments' must be a non-empty list")

    try:
        target_minutes = int(episode_raw.get("target_minutes", 0))
    except (TypeError, ValueError) as exc:
        raise BriefError(f"{brief_path}: 'episode.target_minutes' must be a number") from exc
    if target_minutes <= 0:
        raise BriefError(f"{brief_path}: 'episode.target_minutes' must be greater than zero")

    return Brief(
        name=str(raw["name"]),
        tagline=str(raw.get("tagline", "")),
        format=str(raw["format"]),
        audience=str(raw["audience"]),
        language=str(raw.get("language", "en-IN")),
        tone=tuple(str(item) for item in raw.get("tone", []) or []),
        constraints=tuple(str(item) for item in raw.get("constraints", []) or []),
        episode=Episode(
            target_minutes=target_minutes,
            segments=tuple(_normalise_segment(item) for item in segments),
            cta=str(episode_raw.get("cta", "")),
        ),
        path=brief_path,
    )
