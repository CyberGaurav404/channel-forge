"""Outline building and optional model-written script.

Offline, this produces a full episode outline: beats, word budgets, shot ideas and
the exact prompt for each beat. With an OpenAI-compatible endpoint configured
(LLM_BASE_URL / LLM_MODEL / LLM_API_KEY), it also writes the prose.
"""

from __future__ import annotations

import base64
import json
import os
from pathlib import Path
import urllib.error
import urllib.request
from dataclasses import dataclass, field

DEFAULT_BEATS = (
    ("Hook", 0.12, "Name the stake in one sentence, no intro."),
    ("Setup", 0.15, "Why this matters now; the smallest possible context."),
    ("Point 1", 0.22, "The strongest claim, with its proof."),
    ("Point 2", 0.22, "The claim that makes it useful, not just interesting."),
    ("Objection", 0.15, "The best counter-argument, answered honestly."),
    ("Payoff", 0.14, "What the viewer does with this in the next ten minutes."),
)
WORDS_PER_MINUTE = 145


class LLMError(RuntimeError):
    """Raised when the model endpoint is missing or fails."""


@dataclass
class Beat:
    name: str
    seconds: int
    words: int
    purpose: str
    prompt: str = ""


@dataclass
class Outline:
    topic: str
    target_minutes: int
    audience: str
    beats: list[Beat] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


def build_outline(
    topic: str,
    target_minutes: int = 8,
    audience: str = "curious adults",
    beats: tuple[tuple[str, float, str], ...] = DEFAULT_BEATS,
    research_notes: list[str] | None = None,
) -> Outline:
    total_seconds = target_minutes * 60
    outline = Outline(topic=topic, target_minutes=target_minutes, audience=audience)
    for name, share, purpose in beats:
        seconds = max(int(total_seconds * share), 10)
        outline.beats.append(
            Beat(
                name=name,
                seconds=seconds,
                words=int(seconds / 60 * WORDS_PER_MINUTE),
                purpose=purpose,
                prompt=beat_prompt(topic, name, purpose, int(seconds / 60 * WORDS_PER_MINUTE), audience),
            )
        )
    outline.notes = research_notes or []
    return outline


def beat_prompt(topic: str, name: str, purpose: str, words: int, audience: str) -> str:
    return (
        f"Beat: {name}\nPurpose: {purpose}\nTopic: {topic}\nAudience: {audience}\n"
        f"Length: about {words} words.\n"
        "Rules: original wording, no paraphrase of a single source, name every source inline, "
        "flag anything unverified instead of inventing it."
    )


def render_outline(outline: Outline) -> str:
    lines = [
        f"# Episode outline — {outline.topic}",
        "",
        f"- Target: {outline.target_minutes} min",
        f"- Audience: {outline.audience}",
        f"- Beats: {len(outline.beats)}",
        "",
        "## Beats",
        "",
        "| # | Beat | Seconds | Words | Job |",
        "|---|------|---------|-------|-----|",
    ]
    for index, beat in enumerate(outline.beats, start=1):
        lines.append(
            f"| {index} | {beat.name} | {beat.seconds} | {beat.words} | {beat.purpose} |"
        )
    if outline.notes:
        lines += ["", "## Notes from research", ""]
        lines += [f"- {note}" for note in outline.notes]
    lines += ["", "## Prompts", ""]
    for beat in outline.beats:
        lines += [f"### {beat.name}", "", "```", beat.prompt, "```", ""]
    return "\n".join(lines)


def llm_configured() -> bool:
    return bool(os.environ.get("LLM_BASE_URL") and os.environ.get("LLM_MODEL"))


def _post(payload: dict) -> str:
    """POST to the configured OpenAI-compatible endpoint and return the first message."""
    base = os.environ["LLM_BASE_URL"].rstrip("/")
    body = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        f"{base}/chat/completions",
        data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {os.environ.get('LLM_API_KEY', '')}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:300]
        raise LLMError(f"model endpoint {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise LLMError(f"could not reach the model endpoint: {exc.reason}") from exc
    choices = data.get("choices") or []
    if not choices:
        raise LLMError(f"unexpected model response: {str(data)[:200]}")
    return choices[0].get("message", {}).get("content", "").strip()


def complete(prompt: str, system: str = "", max_tokens: int = 1500) -> str:
    """Call an OpenAI-compatible /chat/completions endpoint."""
    if not llm_configured():
        raise LLMError(
            "no model configured - set LLM_BASE_URL, LLM_MODEL and LLM_API_KEY, "
            "or use the outline/prompt output instead"
        )
    return _post(
        {
            "model": os.environ["LLM_MODEL"],
            "max_tokens": max_tokens,
            "messages": [
                {"role": "system", "content": system or "You write original video scripts."},
                {"role": "user", "content": prompt},
            ],
        }
    )


def vision_configured() -> bool:
    return bool(os.environ.get("LLM_BASE_URL") and (
        os.environ.get("LLM_VISION_MODEL") or os.environ.get("LLM_MODEL")
    ))


def complete_with_image(
    prompt: str,
    image_path: str | Path,
    system: str = "",
    model: str | None = None,
    max_tokens: int = 700,
) -> str:
    """Send one image plus a prompt to a vision-capable model."""
    if not vision_configured() and not model:
        raise LLMError(
            "no vision model configured - set LLM_BASE_URL and LLM_VISION_MODEL "
            "(or LLM_MODEL), or read vision-prompts.md and run them yourself"
        )
    path = Path(image_path)
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    suffix = path.suffix.lower().lstrip(".") or "jpeg"
    mime = "image/png" if suffix == "png" else "image/jpeg"
    return _post(
        {
            "model": model or os.environ.get("LLM_VISION_MODEL") or os.environ["LLM_MODEL"],
            "max_tokens": max_tokens,
            "messages": [
                {"role": "system", "content": system or "You analyse video thumbnails and frames."},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{encoded}"}},
                    ],
                },
            ],
        }
    )


def write_script(outline: Outline, system: str = "") -> str:
    """Write the script beat by beat through the model endpoint."""
    parts = [f"# {outline.topic}", ""]
    for beat in outline.beats:
        parts += [f"## {beat.name}", "", complete(beat.prompt, system=system), ""]
    return "\n".join(parts)
