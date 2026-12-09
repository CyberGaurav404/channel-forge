"""Brand assets: channel icon, banner and thumbnail, drawn locally with Pillow."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ICON_SIZE = (800, 800)          # YouTube channel icon
BANNER_SIZE = (2560, 1440)      # YouTube banner
BANNER_SAFE = (1546, 423)       # area that survives every device crop
THUMBNAIL_SIZE = (1280, 720)

FONT_CANDIDATES = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
)

PALETTE = {
    "bg_top": "#0B1220",
    "bg_bottom": "#1D2A3F",
    "accent": "#22D3EE",
    "accent_alt": "#F97316",
    "text": "#F8FAFC",
    "muted": "#94A3B8",
}


def _font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for candidate in FONT_CANDIDATES:
        if Path(candidate).is_file():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default(size=size)


def _save(image: Image.Image, out: Path) -> Path:
    """Save in the format the file extension asks for."""
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.suffix.lower() in (".jpg", ".jpeg"):
        image.save(out, "JPEG", quality=92)
    else:
        image.save(out, "PNG")
    return out


def font(size: int):
    """Public font loader, shared by other drawing modules."""
    return _font(size)


def _rgb(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[index : index + 2], 16) for index in (0, 2, 4))  # type: ignore[return-value]


def _gradient(size: tuple[int, int], top: str, bottom: str) -> Image.Image:
    width, height = size
    column = Image.new("RGB", (1, height))
    start, end = _rgb(top), _rgb(bottom)
    for y in range(height):
        mix = y / max(height - 1, 1)
        column.putpixel(
            (0, y),
            tuple(round(start[channel] + (end[channel] - start[channel]) * mix) for channel in range(3)),
        )
    return column.resize(size, Image.BILINEAR)


def _wrap(text: str, font, max_width: int, draw: ImageDraw.ImageDraw) -> list[str]:
    lines: list[str] = []
    current = ""
    for word in text.split():
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=font) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def _fitted(text: str, max_width: int, max_height: int, start: int, draw, minimum: int = 24):
    """Largest font size whose wrapped block still fits the box."""
    size = start
    while size > minimum:
        font = _font(size)
        lines = _wrap(text, font, max_width, draw)
        line_height = size * 1.2
        if lines and len(lines) * line_height <= max_height:
            widest = max(draw.textlength(line, font=font) for line in lines)
            if widest <= max_width:
                return font, lines, line_height
        size -= 4
    font = _font(minimum)
    lines = _wrap(text, font, max_width, draw)
    return font, lines, minimum * 1.2


def make_icon(path: str | Path, name: str, palette: dict[str, str] | None = None) -> Path:
    colors = {**PALETTE, **(palette or {})}
    image = _gradient(ICON_SIZE, colors["bg_top"], colors["bg_bottom"])
    draw = ImageDraw.Draw(image)
    width, height = ICON_SIZE
    radius = int(width * 0.38)
    draw.ellipse(
        (width / 2 - radius, height / 2 - radius, width / 2 + radius, height / 2 + radius),
        outline=_rgb(colors["accent"]),
        width=int(width * 0.035),
    )
    letters = "".join(word[0] for word in name.split()[:2]).upper() or "CF"
    font = _font(int(width * 0.3))
    box = draw.textbbox((0, 0), letters, font=font)
    draw.text(
        ((width - (box[2] - box[0])) / 2 - box[0], (height - (box[3] - box[1])) / 2 - box[1]),
        letters,
        font=font,
        fill=_rgb(colors["text"]),
    )
    return _save(image, Path(path))


def make_banner(
    path: str | Path,
    name: str,
    tagline: str = "",
    palette: dict[str, str] | None = None,
) -> Path:
    colors = {**PALETTE, **(palette or {})}
    image = _gradient(BANNER_SIZE, colors["bg_top"], colors["bg_bottom"])
    draw = ImageDraw.Draw(image)
    safe_width, safe_height = BANNER_SAFE
    left = (BANNER_SIZE[0] - safe_width) / 2
    top = (BANNER_SIZE[1] - safe_height) / 2

    draw.rectangle(
        (left, top + safe_height * 0.12, left + safe_width * 0.06, top + safe_height * 0.88),
        fill=_rgb(colors["accent"]),
    )
    text_left = left + safe_width * 0.09
    text_width = int(safe_width * 0.86)

    font, lines, line_height = _fitted(name, text_width, safe_height * 0.45, 130, draw, minimum=60)
    cursor = top + safe_height * 0.16
    for line in lines:
        draw.text((text_left, cursor), line, font=font, fill=_rgb(colors["text"]))
        cursor += line_height

    if tagline:
        tag_font, tag_lines, tag_height = _fitted(
            tagline, text_width, safe_height * 0.25, 54, draw, minimum=30
        )
        cursor += safe_height * 0.05
        for line in tag_lines:
            draw.text((text_left, cursor), line, font=tag_font, fill=_rgb(colors["muted"]))
            cursor += tag_height

    return _save(image, Path(path))


def make_thumbnail(
    path: str | Path,
    headline: str,
    kicker: str = "",
    palette: dict[str, str] | None = None,
) -> Path:
    colors = {**PALETTE, **(palette or {})}
    image = _gradient(THUMBNAIL_SIZE, colors["bg_top"], colors["bg_bottom"])
    draw = ImageDraw.Draw(image)
    width, height = THUMBNAIL_SIZE
    margin = int(width * 0.07)

    draw.rectangle((margin, margin, margin + width * 0.012, height - margin), fill=_rgb(colors["accent_alt"]))

    cursor = margin + height * 0.12
    if kicker:
        kick_font = _font(int(height * 0.075))
        kick_width = draw.textlength(kicker.upper(), font=kick_font)
        draw.rounded_rectangle(
            (margin + 40, cursor - 10, margin + 70 + kick_width, cursor + height * 0.1),
            radius=int(height * 0.05),
            fill=_rgb(colors["accent"]),
        )
        draw.text((margin + 55, cursor), kicker.upper(), font=kick_font, fill=_rgb(colors["bg_top"]))
        cursor += height * 0.19

    font, lines, line_height = _fitted(
        headline, width - margin * 2 - 60, height - cursor - margin, 110, draw, minimum=48
    )
    for line in lines:
        draw.text((margin + 40, cursor), line, font=font, fill=_rgb(colors["text"]))
        cursor += line_height

    return _save(image, Path(path))


def brand_description(name: str, tagline: str, keywords: list[str] | None = None) -> str:
    """Channel description / About text you can paste into YouTube."""
    tags = ", ".join((keywords or [])[:6])
    lines = [
        f"{name} — {tagline}" if tagline else name,
        "",
        f"New video every week. {name} takes one idea and explains it properly: the claim, "
        "the evidence, and what you can do with it.",
        "",
        "What you get here:",
        "- One idea per episode, 6-10 minutes, no filler",
        "- Sources named on screen for every number",
        "- Original scripts, written and fact-checked for each video",
        "",
    ]
    if tags:
        lines += [f"Topics: {tags}", ""]
    lines += [
        "Business enquiries: (your email here)",
        "",
        "#explainer #documentary #education",
    ]
    return "\n".join(lines)


def make_brand_kit(
    outdir: str | Path,
    name: str,
    tagline: str = "",
    headline: str = "",
    kicker: str = "",
    keywords: list[str] | None = None,
    palette: dict[str, str] | None = None,
) -> list[Path]:
    folder = Path(outdir)
    folder.mkdir(parents=True, exist_ok=True)
    made = [
        make_icon(folder / "icon-800.png", name, palette),
        make_banner(folder / "banner-2560x1440.png", name, tagline, palette),
        make_thumbnail(folder / "thumbnail-1280x720.png", headline or tagline or name, kicker, palette),
    ]
    description = brand_description(name, tagline, keywords)
    (folder / "channel-description.txt").write_text(description + "\n", encoding="utf-8")
    made.append(folder / "channel-description.txt")
    return made
