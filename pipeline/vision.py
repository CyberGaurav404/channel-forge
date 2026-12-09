"""Vision pass: read a channel's thumbnails, or frames you supply.

Thumbnails are public images served from i.ytimg.com, so reading them is fine.
Video files are never downloaded - if you want real frames analysed, pass a folder
of frames you own or are licensed to use (`vision --frames <dir>`).
"""

from __future__ import annotations

import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageStat

from .assets import font

THUMB_TEMPLATES = (
    "https://i.ytimg.com/vi/{video_id}/maxresdefault.jpg",
    "https://i.ytimg.com/vi/{video_id}/hqdefault.jpg",
)
FIXTURE_THUMBS = Path(__file__).resolve().parent.parent / "fixtures" / "thumbs"
IMAGE_SUFFIXES = (".jpg", ".jpeg", ".png", ".webp")

THUMBNAIL_PROMPT = """Read this YouTube thumbnail like a channel strategist.
Answer in short labelled lines, nothing else:
TEXT: every word visible, exactly as written
FACE: is a person visible, and what expression
SUBJECT: what the image actually shows
COLOURS: dominant colours and how much contrast there is
COMPOSITION: where the eye lands first, and why
PROMISE: what the thumbnail claims you will get from the video
CLICK: what earns the click, in one sentence
COPY: what to do differently on our own channel - describe the principle, never the artwork
Write "unclear" instead of guessing anything you cannot see."""

FRAME_PROMPT = """Read this frame from a video like an editor.
Answer in short labelled lines, nothing else:
SETTING: where this is
PEOPLE: who or what is on screen, and framing (wide / medium / close)
TEXT: any on-screen text, exactly as written
ROLE: talking head, b-roll, graphic, or screen recording
MOTION: what the framing suggests is happening
RHYTHM: how long a shot like this should stay on screen
COPY: the principle to reuse on our own channel, never the footage
Write "unclear" instead of guessing anything you cannot see."""


@dataclass
class Metrics:
    width: int
    height: int
    brightness: float
    saturation: float
    contrast: float
    detail: float
    palette: list[tuple[str, int]] = field(default_factory=list)

    @property
    def top_colour(self) -> str:
        return self.palette[0][0] if self.palette else "#000000"

    def line(self) -> str:
        return (
            f"{self.width}x{self.height} · brightness {self.brightness} · "
            f"contrast {self.contrast} · saturation {self.saturation} · detail {self.detail}"
        )


@dataclass
class Shot:
    label: str
    path: Path
    metrics: Metrics
    read: str = ""


def local_metrics(path: str | Path) -> Metrics:
    """Colour and layout numbers that need no model."""
    with Image.open(path) as image:
        rgb = image.convert("RGB")
        width, height = rgb.size
        luminance = rgb.convert("L")
        brightness = ImageStat.Stat(luminance).mean[0]
        contrast = ImageStat.Stat(luminance).stddev[0]
        saturation = ImageStat.Stat(rgb.convert("HSV")).mean[1]
        detail = ImageStat.Stat(luminance.filter(ImageFilter.FIND_EDGES)).mean[0]

        small = rgb.resize((160, 90))
        quantised = small.quantize(colors=5, method=Image.Quantize.MEDIANCUT)
        raw = quantised.getpalette() or []
        total = small.size[0] * small.size[1]
        palette: list[tuple[str, int]] = []
        for count, index in sorted(quantised.getcolors() or [], reverse=True):
            red, green, blue = raw[index * 3 : index * 3 + 3]
            palette.append((f"#{red:02X}{green:02X}{blue:02X}", round(count / total * 100)))

    return Metrics(
        width=width,
        height=height,
        brightness=round(brightness, 1),
        saturation=round(saturation, 1),
        contrast=round(contrast, 1),
        detail=round(detail, 1),
        palette=palette,
    )


def fetch_thumbnail(video_id: str, dest_dir: str | Path, timeout: int = 20) -> Path | None:
    """Public thumbnail for a video id; falls back to fixtures/thumbs/<id>.jpg."""
    folder = Path(dest_dir)
    folder.mkdir(parents=True, exist_ok=True)
    for template in THUMB_TEMPLATES:
        url = template.format(video_id=video_id)
        request = urllib.request.Request(url, headers={"User-Agent": "channel-forge/0.1"})
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                data = response.read()
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, OSError):
            continue
        if len(data) < 2000:          # YouTube serves a tiny placeholder for missing sizes
            continue
        target = folder / f"{video_id}.jpg"
        target.write_bytes(data)
        return target

    fallback = FIXTURE_THUMBS / f"{video_id}.jpg"
    return fallback if fallback.is_file() else None


def contact_sheet(
    paths: list[Path],
    out: str | Path,
    labels: list[str] | None = None,
    columns: int = 3,
    cell: tuple[int, int] = (480, 270),
    gap: int = 14,
) -> Path:
    """Grid of every image, numbered, so a human can scan them at once."""
    if not paths:
        raise ValueError("contact_sheet needs at least one image")
    rows = (len(paths) + columns - 1) // columns
    sheet = Image.new(
        "RGB",
        (columns * cell[0] + gap * (columns + 1), rows * cell[1] + gap * (rows + 1)),
        "#0B1220",
    )
    draw = ImageDraw.Draw(sheet)
    badge = font(26)
    for index, path in enumerate(paths):
        column, row = index % columns, index // columns
        left = gap + column * (cell[0] + gap)
        top = gap + row * (cell[1] + gap)
        with Image.open(path) as image:
            thumb = image.convert("RGB").resize(cell, Image.LANCZOS)
        sheet.paste(thumb, (left, top))
        text = (labels[index] if labels and index < len(labels) else str(index + 1))[:3]
        draw.rectangle((left, top, left + 46, top + 40), fill="#22D3EE")
        draw.text((left + 12, top + 6), text, font=badge, fill="#0B1220")
    target = Path(out)
    target.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(target, "JPEG", quality=88)
    return target


def vision_prompt(kind: str = "thumbnail") -> str:
    return FRAME_PROMPT if kind == "frame" else THUMBNAIL_PROMPT


def average_colour(shots: list[Shot]) -> str:
    """Share-weighted mean of every image's palette: the channel's base tone."""
    red = green = blue = total = 0.0
    for shot in shots:
        for value, share in shot.metrics.palette:
            red += int(value[1:3], 16) * share
            green += int(value[3:5], 16) * share
            blue += int(value[5:7], 16) * share
            total += share
    if not total:
        return "#000000"
    return f"#{round(red / total):02X}{round(green / total):02X}{round(blue / total):02X}"


def render_report(
    shots: list[Shot],
    kind: str = "thumbnail",
    channel_title: str = "",
    model_used: bool = False,
) -> str:
    title = "Vision report — thumbnails" if kind == "thumbnail" else "Vision report — frames"
    lines = [f"# {title}", ""]
    if channel_title:
        lines += [f"_Channel: {channel_title}_", ""]
    lines += [
        "| # | Image | Brightness | Contrast | Saturation | Detail | Top colour |",
        "|---|-------|-----------|----------|------------|--------|------------|",
    ]
    for index, shot in enumerate(shots, start=1):
        metrics = shot.metrics
        label = shot.label.replace("|", "/")[:60]
        lines.append(
            f"| {index} | {label} | {metrics.brightness} | {metrics.contrast} "
            f"| {metrics.saturation} | {metrics.detail} | {metrics.top_colour} |"
        )

    if shots:
        brightness = round(sum(shot.metrics.brightness for shot in shots) / len(shots), 1)
        contrast = round(sum(shot.metrics.contrast for shot in shots) / len(shots), 1)
        detail = round(sum(shot.metrics.detail for shot in shots) / len(shots), 1)
        base_tone = average_colour(shots)

        lines += ["", "## What repeats", ""]
        lines.append(f"- Average brightness {brightness}/255 - " + (
            "dark, high-contrast style" if brightness < 90
            else "mid-tone" if brightness < 160
            else "bright, flat-lit style"
        ))
        lines.append(f"- Average contrast {contrast}/255, detail {detail}/255")
        lines.append(f"- Base tone across every image: {base_tone}")
        lines.append(
            "- Saturation average "
            f"{round(sum(shot.metrics.saturation for shot in shots) / len(shots), 1)}/255"
        )
        lines.append("- Build our own thumbnails from these numbers, not from these pictures.")

    lines += ["", "## Image by image", ""]
    for index, shot in enumerate(shots, start=1):
        lines += [f"### {index}. {shot.label}", ""]
        lines += [f"- {shot.metrics.line()}", f"- File: `{shot.path.name}`", ""]
        lines.append(
            "- Palette: "
            + ", ".join(f"{colour} ({share}%)" for colour, share in shot.metrics.palette[:4])
        )
        lines.append("")
        if shot.read:
            lines += ["**Read:**", "", shot.read, ""]
        elif not model_used:
            lines += [
                "_No vision model configured. The prompt for this image is in "
                "`vision-prompts.md` — paste it with the image into any vision model._",
                "",
            ]
    return "\n".join(lines)


def render_prompts(shots: list[Shot], kind: str = "thumbnail") -> str:
    lines = [
        "# Vision prompts",
        "",
        "Run each block with its image in any vision-capable model.",
        "",
    ]
    prompt = vision_prompt(kind)
    for index, shot in enumerate(shots, start=1):
        lines += [f"## {index}. {shot.label}", "", f"Image: `{shot.path.name}`", "", "```", prompt, "```", ""]
    return "\n".join(lines)
