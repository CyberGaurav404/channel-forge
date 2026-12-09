"""Ask before building: the smallest set of questions that changes the output.

A pipeline that guesses the topic, the length and whether there is a presenter
produces something plausible and wrong. This module holds the questions an agent
should put to the human first, and the rule that only five of them are worth asking.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field

MAX_QUESTIONS = 5

RULES = (
    "Ask these in one batch, never one at a time. Ask at most five. Wait for the answers "
    "before writing anything. Where an answer would not change the output, take the default "
    "and say so."
)


@dataclass(frozen=True)
class Question:
    key: str
    text: str
    why: str
    default: str = ""
    choices: tuple[str, ...] = ()
    required: bool = False

    def line(self) -> str:
        choices = f" (choose: {', '.join(self.choices)})" if self.choices else ""
        return f"{self.text}{choices}"


TOPIC = Question(
    key="topic",
    text="What is this episode about, in your own words?",
    why="the outline, the script and the thumbnail headline all come from it",
    required=True,
)
AUDIENCE = Question(
    key="audience",
    text="Who is it for?",
    why="it decides tone, examples and how much background to explain",
    default="curious adults",
)
MINUTES = Question(
    key="minutes",
    text="How long should the episode be?",
    why="the word budget and the number of beats follow from it",
    default="8",
)
ON_CAMERA = Question(
    key="on_camera",
    text="Will you appear on camera?",
    why="the presenter share changes both the feasibility score and the script format",
    default="voiceover only",
    choices=("yes, on camera", "voiceover only", "avatar / AI presenter"),
)
FOOTAGE = Question(
    key="footage",
    text="Can you shoot or license real footage?",
    why="this is the one part AI cannot do, so it has to be settled first",
    default="no",
    choices=("yes, I can shoot", "I can license it", "no"),
)
LANGUAGE = Question(
    key="language",
    text="Which language will the video be in?",
    why="the script, the captions and the TTS voice all hang off it",
    default="en-IN",
)
TRANSCRIPT = Question(
    key="transcript",
    text="Do you have the reference video's transcript?",
    why="without it the feasibility read stays metadata-only",
    default="no",
)
CADENCE = Question(
    key="cadence",
    text="How many videos a week are you aiming for?",
    why="cadence sets the production budget per episode",
    default="1",
)


def build_questions(
    topic: str | None = None,
    audience: str | None = None,
    minutes: int | str | None = None,
    language: str | None = None,
    on_camera: str | None = None,
    footage: str | None = None,
    transcript: str | None = None,
    cadence: str | None = None,
    limit: int = MAX_QUESTIONS,
) -> list[Question]:
    """Only what is still unknown, in priority order, capped at `limit`."""
    known = {
        "topic": topic,
        "audience": audience,
        "minutes": minutes,
        "language": language,
        "on_camera": on_camera,
        "footage": footage,
        "transcript": transcript,
        "cadence": cadence,
    }
    ordered = (TOPIC, AUDIENCE, MINUTES, ON_CAMERA, FOOTAGE, LANGUAGE, TRANSCRIPT, CADENCE)
    return [question for question in ordered if not known.get(question.key)][:limit]


def render_questions(questions: list[Question], link: str = "", channel: str = "") -> str:
    count = len(questions)
    heading = f"# Before I start — {count} question" + ("s" if count != 1 else "")
    lines = [heading, ""]
    if link:
        lines += [f"Link: {link}", ""]
    if channel:
        lines += [f"Channel: {channel}", ""]
    if not questions:
        lines += ["_Nothing missing — everything needed is already known._", ""]
        return "\n".join(lines)

    lines += [f"_{RULES}_", "", "## Questions", ""]
    for index, question in enumerate(questions, start=1):
        lines.append(f"**{index}. {question.line()}**")
        lines.append(f"   - Why: {question.why}")
        if question.default:
            lines.append(f"   - If you'd rather not choose: {question.default}")
        elif question.required:
            lines.append("   - This one has no default; it decides everything else.")
        lines.append("")

    lines += ["## Reply template", "", "```"]
    for question in questions:
        lines.append(f"{question.key}: ")
    lines += ["```", ""]
    lines += [
        "## While you wait",
        "",
        "Do not start the outline, the script or the assets. Reading public metadata and the "
        "transcript is fine — that work does not depend on these answers.",
        "",
    ]
    return "\n".join(lines)


def render_json(questions: list[Question], link: str = "") -> str:
    payload = {
        "link": link,
        "rules": RULES,
        "questions": [asdict(question) for question in questions],
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)
