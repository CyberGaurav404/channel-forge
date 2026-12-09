# 3 · Plan the assets before generating any

Every asset gets a line: what it is, where it comes from, what licence, what state.

| Asset | Source options | Default |
|---|---|---|
| Script | written here from several sources | this repo |
| Voiceover | TTS you have rights to; your own recording | TTS, disclosed if synthetic |
| Stills / b-roll | generated images, or CC0 / public domain stock | generated, with stock as fallback |
| Screen graphics | drawn from data with code (`pipeline/assets.py`) | code |
| Music | licensed library, or CC0 audio | licensed |
| Thumbnail / icon / banner | `brand` command, then refine | code |

## Copyright-free material

These are real, widely used sources — check the licence on each item, not just the site:

- **Wikimedia Commons** — public domain and CC-BY; attribution required for most CC-BY.
- **Pexels / Pixabay / Openverse** — free licences, no attribution for most items, read the
  per-item terms.
- **Freesound** — audio, licence varies per sound (CC0 to CC-BY-NC).
- **Internet Archive** — public domain film and audio; verify the item's rights statement.
- **Government open data portals** — charts and figures, usually with attribution.

Record what you used, where from, and under which licence, in `outputs/credits.md`. If you
cannot name the licence, you cannot use the asset.

## Generated assets

- Generate at the aspect ratio you need: 16:9 for stills and video, 1:1 for the icon.
- Keep a prompt log per asset (`outputs/prompts/`), so a shot can be regenerated.
- Disclose synthetic media where the platform or law requires it.
- No prompt that asks for a real person's likeness, voice or brand.

## Where the plan goes

```
outputs/
  script.md
  voiceover/vo.mp3
  stills/01.png 02.png 03.png ...
  prompts/
  credits.md
  episode.srt
  final.mp4
```
