"""Expand a brief into an episode beat sheet."""

from __future__ import annotations

from dataclasses import dataclass

from .brief import WORDS_PER_MINUTE, Brief


@dataclass(frozen=True)
class Beat:
    index: int
    segment: str
    minutes: float
    words: int
    prompt: str


def build_plan(brief: Brief) -> list[Beat]:
    """Spend the episode budget across segments: a short hook, even body beats."""
    segments = brief.episode.segments
    total = brief.episode.target_minutes
    count = len(segments)

    if count > 2:
        hook_minutes = round(total / count * 0.4, 1)
        body_minutes = round((total - hook_minutes) / (count - 1), 1)
        budgets = [hook_minutes] + [body_minutes] * (count - 1)
    else:
        budgets = [round(total / count, 1)] * count

    beats: list[Beat] = []
    for position, (segment, minutes) in enumerate(zip(segments, budgets, strict=False), start=1):
        beats.append(
            Beat(
                index=position,
                segment=segment,
                minutes=minutes,
                words=int(minutes * WORDS_PER_MINUTE),
                prompt="prompts/hook.md" if position == 1 and count > 2 else "prompts/segment.md",
            )
        )
    return beats


def render_plan(brief: Brief, beats: list[Beat]) -> str:
    """Render the beat sheet as Markdown."""
    lines = [
        f"# Episode plan — {brief.name}",
        "",
        f"_{brief.tagline}_" if brief.tagline else "",
        "",
        f"- Format: {brief.format}",
        f"- Audience: {brief.audience}",
        f"- Language: {brief.language}",
        f"- Tone: {', '.join(brief.tone) if brief.tone else 'n/a'}",
        f"- Target length: {brief.episode.target_minutes} min",
        f"- Segments: {len(beats)}",
        "",
        "## Beat sheet",
        "",
        "| # | Segment | Minutes | Words | Prompt |",
        "|---|---------|---------|-------|--------|",
    ]
    for beat in beats:
        lines.append(
            f"| {beat.index} | {beat.segment} | {beat.minutes} | {beat.words} | `{beat.prompt}` |"
        )

    if brief.episode.cta:
        lines += ["", f"**CTA:** {brief.episode.cta}"]

    if brief.constraints:
        lines += ["", "## Constraints", ""]
        lines += [f"- {item}" for item in brief.constraints]

    planned = round(sum(beat.minutes for beat in beats), 1)
    lines += [
        "",
        f"_Planned runtime: {planned} min against a {brief.episode.target_minutes} min target._",
        "",
    ]
    return "\n".join(line for line in lines if line is not None)
