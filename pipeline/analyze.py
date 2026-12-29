"""Turn a channel snapshot and a transcript into readable analysis."""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass

from .research import Channel
from .transcript import Cue, full_text

STOPWORDS = set(
    ["a", "about", "above", "after", "again", "against", "all", "am", "an", "and", "any", "are", "aren't", "as", "at", "be", "because", "been", "before", "being", "below", "between", "both", "but", "by", "can", "cannot", "could", "couldn't", "did", "didn't", "do", "does", "doesn't", "doing", "don't", "down", "during", "each", "few", "for", "from", "further", "had", "hadn't", "has", "hasn't", "have", "haven't", "having", "he", "her", "here", "hers", "herself", "him", "himself", "his", "how", "i", "if", "in", "into", "is", "isn't", "it", "its", "itself", "let's", "me", "more", "most", "mustn't", "my", "myself", "no", "nor", "not", "of", "off", "on", "once", "only", "or", "other", "ought", "our", "ours", "ourselves", "out", "over", "own", "same", "shan't", "she", "should", "shouldn't", "so", "some", "such", "than", "that", "the", "their", "theirs", "them", "themselves", "then", "there", "these", "they", "this", "those", "through", "to", "too", "under", "until", "up", "very", "was", "wasn't", "we", "were", "weren't", "what", "when", "where", "which", "while", "who", "whom", "why", "with", "won't", "would", "wouldn't", "you", "your", "yours", "yourself", "yourselves", "also", "going", "get", "got", "just", "like", "know", "think", "really", "thing", "things", "lot", "want", "one", "two", "three", "make", "makes", "made", "say", "said", "says", "now", "new", "way", "well", "much", "many", "still", "even", "back", "around", "actually", "basically", "kind", "sort", "maybe", "right", "yeah", "okay", "look", "looking", "see", "seen", "come", "came", "goes", "went", "give", "given", "take", "taken", "every", "another", "something", "anything", "everything", "nobody", "someone", "people"]
)
WORD_RE = re.compile(r"[A-Za-z][A-Za-z'-]{2,}")


@dataclass(frozen=True)
class Block:
    index: int
    start: float
    end: float
    words: int
    opening: str

    @property
    def seconds(self) -> float:
        return round(self.end - self.start, 1)


def tokens(text: str) -> list[str]:
    return [word.lower().strip("-'") for word in WORD_RE.findall(text)]


def keywords(text: str, limit: int = 15) -> list[tuple[str, int]]:
    """Unigrams and bigrams that carry meaning, most frequent first."""
    words = tokens(text)
    singles = Counter(word for word in words if len(word) > 3 and word not in STOPWORDS)
    pairs: Counter[str] = Counter()
    for left, right in zip(words, words[1:], strict=False):
        if left in STOPWORDS or right in STOPWORDS or len(left) < 3 or len(right) < 3:
            continue
        pairs[f"{left} {right}"] += 1
    combined = Counter()
    combined.update(singles)
    combined.update(pairs)
    return combined.most_common(limit)


def hook_text(cues: list[Cue], seconds: float = 15) -> str:
    return " ".join(cue.text for cue in cues if cue.start < seconds).strip()


def find_blocks(cues: list[Cue], gap: float = 1.5, max_seconds: float = 45) -> list[Block]:
    """Group cues into sections: a pause, or a long run, starts a new block."""
    groups: list[list[Cue]] = []
    current: list[Cue] = []
    for cue in cues:
        if current and (
            cue.start - current[-1].end > gap or cue.end - current[0].start > max_seconds
        ):
            groups.append(current)
            current = []
        current.append(cue)
    if current:
        groups.append(current)

    blocks: list[Block] = []
    for index, group in enumerate(groups, start=1):
        opening = " ".join(cue.text for cue in group)[:110]
        blocks.append(
            Block(
                index=index,
                start=group[0].start,
                end=group[-1].end,
                words=sum(cue.words for cue in group),
                opening=opening.strip(),
            )
        )
    return blocks


def transcript_stats(cues: list[Cue]) -> dict[str, float]:
    duration = cues[-1].end - cues[0].start if cues else 0.0
    words = sum(cue.words for cue in cues)
    spoken = sum(cue.seconds for cue in cues) or duration or 1.0
    return {
        "cues": len(cues),
        "duration_seconds": round(duration, 1),
        "words": words,
        "words_per_minute": round(words / (spoken / 60), 1),
        "average_cue_seconds": round(spoken / len(cues), 2) if cues else 0.0,
    }


def pace_note(wpm: float) -> str:
    if wpm >= 180:
        return "very fast (high-retention style)"
    if wpm >= 155:
        return "fast, typical of talking-head YouTube"
    if wpm >= 130:
        return "calm explainer pace"
    return "slow, documentary pace"


def title_patterns(titles: list[str]) -> dict[str, object]:
    if not titles:
        return {"count": 0}
    words = [len(title.split()) for title in titles]
    numbered = sum(1 for title in titles if re.search(r"\d", title))
    questions = sum(1 for title in titles if title.strip().endswith("?"))
    shouted = sum(1 for title in titles if title.isupper())
    word_counts = Counter(
        word.lower() for title in titles for word in WORD_RE.findall(title)
        if word.lower() not in STOPWORDS
    )
    return {
        "count": len(titles),
        "average_words": round(sum(words) / len(words), 1),
        "with_number": numbered,
        "as_question": questions,
        "all_caps": shouted,
        "common_words": word_counts.most_common(8),
    }


def transcript_report(cues: list[Cue], title: str = "", channel: Channel | None = None) -> str:
    stats = transcript_stats(cues)
    blocks = find_blocks(cues)
    lines = [f"# Transcript analysis — {title or 'episode'}", ""]
    if channel:
        lines += [f"_Channel: {channel.title} ({channel.handle or channel.id})_", ""]

    lines += [
        "## Overview",
        "",
        f"- Length: {stats['duration_seconds']} s ({round(stats['duration_seconds'] / 60, 1)} min)",
        f"- Cues: {stats['cues']}, words: {stats['words']}",
        f"- Pace: {stats['words_per_minute']} words/min — {pace_note(stats['words_per_minute'])}",
        f"- Average cue: {stats['average_cue_seconds']} s",
        "",
        "## Hook (first 15 s)",
        "",
        f"> {hook_text(cues) or '(nothing in the first 15 s)'}",
        "",
        f"## Structure — {len(blocks)} sections",
        "",
        "| # | Starts | Seconds | Words | Opening |",
        "|---|--------|---------|-------|---------|",
    ]
    for block in blocks:
        opening = block.opening.replace("|", "/")
        lines.append(
            f"| {block.index} | {int(block.start // 60)}:{int(block.start % 60):02d} "
            f"| {block.seconds} | {block.words} | {opening} |"
        )

    lines += ["", "## Recurring terms", ""]
    for term, count in keywords(full_text(cues)):
        lines.append(f"- {term} — {count}")

    lines += [
        "",
        "## What to borrow",
        "",
        "- The opening line above is the pattern to copy, not the words: name the stake in one sentence.",
        f"- Sections run {round(sum(b.seconds for b in blocks) / max(len(blocks), 1))} s on average — "
        "match that rhythm in your own outline.",
        "- Keep the pace near the channel's words/min, it is what the audience expects.",
        "",
    ]
    return "\n".join(lines)


def channel_report(channel: Channel) -> str:
    videos = sorted(channel.videos, key=lambda video: video.views, reverse=True)
    patterns = title_patterns([video.title for video in channel.videos])
    lines = [
        f"# Channel report — {channel.title}",
        "",
        f"_Source: {channel.source}_",
        "",
        "## Numbers",
        "",
        f"- Handle: {channel.handle or '(none)'}",
        f"- Subscribers: {channel.subscribers:,}",
        f"- Videos: {channel.video_count:,}",
        f"- Total views: {channel.total_views:,}",
        f"- Country: {channel.country or '(unlisted)'}",
        f"- Average length: {channel.average_minutes} min",
        "",
        "## About text",
        "",
        (channel.description.strip() or "(empty)"),
        "",
        "## Top videos",
        "",
        "| Views | Length | Published | Title |",
        "|-------|--------|-----------|-------|",
    ]
    for video in videos[:8]:
        lines.append(
            f"| {video.views:,} | {video.minutes} min | {video.published[:10]} | {video.title.replace('|', '/')} |"
        )

    if patterns["count"]:
        lines += [
            "",
            "## Title patterns",
            "",
            f"- Titles sampled: {patterns['count']}",
            f"- Average length: {patterns['average_words']} words",
            f"- With a number: {patterns['with_number']}",
            f"- As a question: {patterns['as_question']}",
            "- Most used words: "
            + ", ".join(f"{word} ({count})" for word, count in patterns["common_words"]),
        ]

    if channel.keywords:
        lines += ["", "## Channel tags", "", ", ".join(channel.keywords[:20])]

    lines += [
        "",
        "## Reading",
        "",
        f"- Views per video average: "
        f"{round(channel.total_views / channel.video_count) if channel.video_count else 0:,}",
        "- The top video above shows which promise the audience rewards; build the new channel's "
        "promise from that, not from the video itself.",
        "",
    ]
    return "\n".join(lines)
