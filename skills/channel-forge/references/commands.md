# Commands

`python -m pipeline.cli <command>` — every command has `--help`.

| Command | Use it for | Key flags |
|---|---|---|
| `interview` | the questions to ask before starting | `--link`, `--json`, `--topic`, `--minutes` |
| `state` | what exists / what is next | `init --have "icon,banner"`, `show`, `mark --item --status`, `next` |
| `research` | channel metadata and title patterns | `--channel`, `--out`, `--limit` |
| `vision` | thumbnails (or a frames folder) | `--channel` or `--frames`, `--limit`, `--no-model` |
| `ingest` | one video in, with a rights record | `--url`, `--rights`, `--note`, `--probe`, `--no-subs` |
| `inspect` | a local video: frames + colour | `--video`, `--every`, `--width`, `--limit`, `--no-model` |
| `analyze` | a subtitle file | `--transcript`, `--title`, `--out` |
| `feasibility` | can AI make it, and how much | `--video` or `--channel`, `--transcript`, `--out` |
| `outline` | beats, word budgets, prompts | `--topic`, `--minutes`, `--audience` |
| `script` | written script (needs `LLM_*`) | `--topic`, `--minutes`, `--out` |
| `captions` | script → timed `.srt` | `--script`, `--out`, `--wpm` |
| `assemble` | stills + voice + captions → ffmpeg | `--images`, `--audio`, `--srt`, `--out`, `--run` |
| `brand` | icon, banner, thumbnail, description | `--name`, `--tagline`, `--headline`, `--kicker`, `--out` |
| `plan` | brief YAML → beat sheet | `--channel brief.yaml` |
| `kit` | research + analysis + outline + brand in one run | `--channel`, `--transcript`, `--out` |

## Typical sequence

```bash
python -m pipeline.cli interview --link "<channel or video>"
python -m pipeline.cli state init --channel "<link>" --topic "<topic>" --have "<what exists>"
python -m pipeline.cli research --channel "<link>" --out outputs/research
python -m pipeline.cli vision   --channel "<link>" --out outputs/vision
python -m pipeline.cli feasibility --channel "<link>" --transcript ep.srt --out outputs/feasibility
python -m pipeline.cli outline --topic "<our promise>" --minutes 8 --out outputs/outline.md
python -m pipeline.cli captions --script outputs/script.md --out outputs/episode.srt
python -m pipeline.cli brand --name "<name>" --tagline "<line>" --out outputs/brand
python -m pipeline.cli assemble --images outputs/stills --audio vo.mp3 --srt outputs/episode.srt \
  --out outputs/final.mp4 --run
```

## Fixtures, for a run without keys

```bash
python -m pipeline.cli kit --channel fixtures/sample-channel.json \
  --transcript fixtures/sample-episode.srt --topic "test" --out outputs/kit
python -m pipeline.cli feasibility --video fixtures/sample-video.json --out outputs/feasibility
```
