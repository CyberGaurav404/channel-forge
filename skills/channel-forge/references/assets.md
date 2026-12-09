# Choosing assets

| Asset | Options | Default |
|---|---|---|
| Script | written here from several sources | this pipeline |
| Voiceover | licensed TTS, or your own recording | TTS, disclosed if synthetic |
| Stills / b-roll | generated images, or CC0 / public-domain stock | generated, stock as fallback |
| Screen graphics | drawn from data with code (`pipeline/assets.py`) | code |
| Music | licensed library, or CC0 audio | licensed |
| Thumbnail / icon / banner | `brand`, then refine | code |

## Copyright-free sources

Check the licence on each **item**, not just the site:

- **Wikimedia Commons** — public domain and CC-BY; attribution for most CC-BY.
- **Pexels / Pixabay / Openverse** — free licences, no attribution for most items.
- **Freesound** — audio, licence varies per sound.
- **Internet Archive** — public-domain film and audio; verify the item's rights statement.
- **Government open data portals** — figures and charts, usually with attribution.

Record each use in `credits.md`: item, source URL, licence, author.

## Generated assets

- Generate at the aspect ratio you need: 16:9 stills, 1:1 icon.
- Keep a prompt log per asset so a shot can be regenerated.
- Disclose synthetic media where the platform or law requires it.
- No prompt that asks for a real person's likeness, voice or brand.

## Output layout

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
