"""Project state: what exists, what is missing, what to do next.

An agent that re-makes a thumbnail the user already has is wasting the user's time.
Every deliverable is tracked as one of three states:

  missing  - not made yet, the agent should make it
  have     - the user already has it, leave it alone
  done     - made by this run, do not redo it
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

DELIVERABLES: tuple[tuple[str, str, str], ...] = (
    ("name", "Channel name", "brand --name ..."),
    ("channel_description", "Channel description", "brand"),
    ("icon", "Channel icon 800x800", "brand"),
    ("banner", "Channel banner 2560x1440", "brand"),
    ("script", "Episode script", "outline, then write"),
    ("voiceover", "Voiceover audio", "your TTS of choice"),
    ("srt", "Captions", "captions --script ..."),
    ("thumbnail", "Episode thumbnail 1280x720", "brand"),
    ("visuals", "Shots or generated images", "your image/video tool"),
    ("edit", "Assembled video", "assemble"),
    ("metadata", "Title, description, tags", "from the outline"),
)

STATUSES = ("missing", "have", "done")


class StateError(ValueError):
    """Raised when a state file is malformed or a name is unknown."""


@dataclass
class Project:
    channel_link: str = ""
    video_link: str = ""
    topic: str = ""
    language: str = "en-IN"
    minutes: int = 8
    on_camera: str = ""
    footage: str = ""
    items: dict[str, str] = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        for key, _, _ in DELIVERABLES:
            self.items.setdefault(key, "missing")

    def status(self, key: str) -> str:
        return self.items.get(key, "missing")

    def remaining(self) -> list[tuple[str, str, str]]:
        return [item for item in DELIVERABLES if self.status(item[0]) == "missing"]

    def ready(self) -> list[tuple[str, str, str]]:
        return [item for item in DELIVERABLES if self.status(item[0]) != "missing"]

    def mark(self, key: str, status: str) -> None:
        known = {item[0] for item in DELIVERABLES}
        if key not in known:
            raise StateError(f"unknown deliverable {key!r} - one of: {', '.join(sorted(known))}")
        if status not in STATUSES:
            raise StateError(f"unknown status {status!r} - one of: {', '.join(STATUSES)}")
        self.items[key] = status


def new_project(
    channel_link: str = "",
    video_link: str = "",
    topic: str = "",
    language: str = "en-IN",
    minutes: int = 8,
    on_camera: str = "",
    footage: str = "",
) -> Project:
    return Project(
        channel_link=channel_link,
        video_link=video_link,
        topic=topic,
        language=language,
        minutes=minutes,
        on_camera=on_camera,
        footage=footage,
    )


def load(path: str | Path) -> Project:
    source = Path(path)
    if not source.is_file():
        raise StateError(f"state file not found: {source}")
    raw = json.loads(source.read_text(encoding="utf-8"))
    project = Project(
        channel_link=raw.get("channel_link", ""),
        video_link=raw.get("video_link", ""),
        topic=raw.get("topic", ""),
        language=raw.get("language", "en-IN"),
        minutes=int(raw.get("minutes", 8)),
        on_camera=raw.get("on_camera", ""),
        footage=raw.get("footage", ""),
        notes=list(raw.get("notes", [])),
    )
    for key, status in (raw.get("items") or {}).items():
        if key in project.items:
            project.items[key] = status if status in STATUSES else "missing"
    return project


def save(project: Project, path: str | Path) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(asdict(project), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return target


def render(project: Project) -> str:
    """A checklist an agent can act on: what is left, what to leave alone."""
    lines = ["# Project state", ""]
    if project.topic:
        lines += [f"- Topic: {project.topic}"]
    if project.channel_link:
        lines += [f"- Channel: {project.channel_link}"]
    if project.video_link:
        lines += [f"- Reference video: {project.video_link}"]
    lines += [f"- Length: {project.minutes} min · Language: {project.language}"]

    remaining = project.remaining()
    lines += ["", "## Still to do", ""]
    if remaining:
        lines += [f"- [ ] **{label}** (`{key}`) — `{command}`" for key, label, command in remaining]
    else:
        lines.append("- nothing left")

    ready = project.ready()
    lines += ["", "## Leave alone", ""]
    if ready:
        lines += [f"- [x] {label} (`{key}`) — {project.status(key)}" for key, label, _ in ready]
    else:
        lines.append("- nothing yet")

    if project.notes:
        lines += ["", "## Notes", ""] + [f"- {note}" for note in project.notes]

    lines += [
        "",
        "## Rule",
        "",
        "`have` means the user already made it: never regenerate it, never overwrite it. "
        "`done` means this run made it: skip it on a re-run.",
        "",
    ]
    return "\n".join(lines)


def next_step(project: Project) -> str:
    remaining = project.remaining()
    if not remaining:
        return "Everything is accounted for. Review the output, then publish."
    key, label, command = remaining[0]
    return f"Next: {label} (`{key}`) — `{command}`"
