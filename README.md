# channel-forge

Point it at a channel link, get a research pack back: the channel's numbers and title
patterns, an analysis of a reference episode's transcript, an episode outline with a
prompt per beat, timed `.srt` captions, and a ready brand kit (icon, banner, thumbnail,
channel description).

Everything it produces is **original**. It reads public metadata and transcripts to
learn *how* a format works, then helps you build your own version of it.

## What it does

| Command | Input | Output |
|---|---|---|
| `research` | channel URL, `@handle`, `UC...` id | `channel.json`, `channel-report.md` |
| `analyze` | `.srt` / `.vtt` / `.json` subtitle file | `transcript-analysis.md` |
| `outline` | a topic | beat sheet, word budgets, one prompt per beat |
| `script` | a topic | full script, written through your model endpoint |
| `captions` | a plain-text script | timed `.srt` |
| `brand` | name + tagline | 800×800 icon, 2560×1440 banner, 1280×720 thumbnail, description |
| `ingest` | one video URL + a stated right | the file, its subtitles, thumbnail and `rights.json` |
| `inspect` | a local video file | frames every N seconds, colour metrics, contact sheet, optional vision read |
| `state` | what you already have | a checklist of what is missing, and the next command |
| `assemble` | stills + voiceover + captions | the ffmpeg command that makes the video (or the file, with `--run`) |
| `interview` | what you already know (flags, or nothing) | the ≤5 questions worth asking, with defaults and a reply template |
| `feasibility` | video or channel link (+ its transcript) | a score: can AI make this, which components it can carry, what you must shoot |
| `vision` | channel link, or a folder of frames | contact sheet, thumbnail metrics, per-image vision prompts (and reads, with a vision model) |
| `kit` | channel link (+ optional transcript) | all of the above in one folder, including the vision pass |
| `plan` | a channel brief YAML | episode beat sheet for that format |

## Quickstart

```bash
pip install -r requirements.txt

# whole pipeline on the bundled sample data - no keys needed
python -m pipeline.cli kit \
  --channel fixtures/sample-channel.json \
  --transcript fixtures/sample-episode.srt \
  --topic "Why your city is always out of water" \
  --out outputs/kit
```

With a real channel:

```bash
export YOUTUBE_API_KEY=...          # https://console.cloud.google.com/apis/credentials
python -m pipeline.cli research --channel "https://www.youtube.com/@somechannel"
python -m pipeline.cli kit --channel "@somechannel" --transcript my-episode.srt
```

Tests:

```bash
python -m unittest discover -s tests -v
```

## Reading a video you have the right to

```bash
python -m pipeline.cli ingest --url "https://youtu.be/<id>" --rights own --note "my channel"
python -m pipeline.cli inspect --video media/<id>.mp4 --every 5
```

`ingest` is deliberately narrow: one video, a stated right (own / licensed / creative-commons /
public-domain / permission), a `rights.json` record, and no channel or playlist URLs. It
refuses bulk work by design. Without the right, the pipeline still works from metadata,
thumbnails and a transcript you already have.

`inspect` is the frame-level read: frames every N seconds, brightness/contrast/saturation/
detail per frame, a contact sheet, and — with `LLM_VISION_MODEL` set — what a vision model sees
in each frame. Needs ffmpeg (`pip install imageio-ffmpeg` gives you one).

## Install it as an agent skill

The same pipeline ships as a skill folder, so an agent that reads a skills directory can pick
it up without being told anything:

```bash
bash install-skill.sh                              # links into ~/.claude/skills/channel-forge
bash install-skill.sh --dir ~/.codex/skills        # or any skills folder
bash install-skill.sh --copy                       # copy instead of symlink
```

Or by hand, exactly as you would any skill:

```bash
cp -r skills/channel-forge ~/.claude/skills/
```

The skill is self-contained: `SKILL.md` (frontmatter + the flow), `references/` (commands,
gates, feasibility, style card, restrictions, policy, assets), `agents/openai.yaml` for
Codex-style manifests, and `scripts/check-env.sh` which reports what the environment can
actually do. The commands themselves come from this repo, so install it first.

## The playbook

`playbook/` is the order of work: ask and take inventory, read the reference, decide what AI
can carry, plan the assets, produce, package. `PROMPT.md` is the three-line prompt to hand an
agent with two links. `playbook/restrictions.md` is what the agent must refuse, and what to
offer instead. `gates.md` is the stop-and-report discipline, `style-card.md` is the one-page
format description, `policy.md` is the platform rules that decide whether it can be published.

Two commands make the playbook enforceable rather than aspirational: `state` tracks every
deliverable as `missing` / `have` / `done` so nothing the user already has gets regenerated,
and `assemble` turns stills plus voiceover plus captions into one ffmpeg command.

```bash
python -m pipeline.cli state init --channel "<link>" --topic "<topic>" --have "icon,banner"
python -m pipeline.cli state show
python -m pipeline.cli assemble --images outputs/stills --audio vo.mp3 --srt ep.srt --out final.mp4
```

## Asking first

The pipeline can guess the topic, the length and whether there is a presenter — and produce
something plausible and wrong. `interview` returns only the questions that change the
output, in priority order, capped at five, each with a default:

```bash
python -m pipeline.cli interview --link "https://youtu.be/xxxx" --json
```

Rules baked into the output: one batch, five at most, wait for answers, take the default
only where the answer cannot change the result. `AGENT-TASK.md` makes this Step 0, so an
agent picking the repo up asks before it builds.

## Handing it to a coding agent

`AGENT-TASK.md` is a fill-in task file: paste it to Codex or Claude Code with a repo URL, a
channel or video link and (optionally) a transcript path. The agent sets the repo up, runs
feasibility, reads the format, builds the original version and reports back in a fixed
shape. The rules it must keep are in the same file and in `AGENTS.md`.

## The vision pass

`vision` reads the channel's public **thumbnails** (and, with `--frames`, frames you supply):
brightness, contrast, saturation, edge detail, palette and a share-weighted base tone for the
set — then, if a vision model is configured, on-screen text, faces, composition and the
promise each thumbnail makes. Output is a numbered contact sheet plus a report.

What it will not do is download the videos to pull frames out. Thumbnails are public images;
video files are not, and the structure you actually need is in the transcript. Frames from
your own episodes are welcome via `--frames`. Details in `docs/vision.md`.

## Where the transcripts come from

`analyze` and `kit` take a **subtitle file you provide** — one you exported yourself, one
from a creator who shared it, or the captions of your own videos. That is deliberate: see
the next section.

## What this project will not do

- **It does not download videos.** Scraping or downloading other people's uploads breaks
  YouTube's terms and, usually, their copyright. Nothing in the pipeline needs the video
  file: titles, lengths, view counts and tags come from the official Data API, and the
  transcript is what carries the structure.
- **It does not re-upload or re-cut another channel's content**, and it does not clone a
  real person's voice, face or name. Assets are drawn locally, scripts are written fresh.
- **It will not invent facts.** Beats carry a "flag it, don't fill it" rule, and the
  outline asks for sources inline.

Full reasoning in `docs/guardrails.md`.

## For coding agents

`AGENTS.md` is written for Codex, Claude Code, Cursor or any agent that picks this repo up:
ground truth (Python 3.12, two dependencies), the rules that must not bend (no video
downloads, no re-uploads, no invented facts), how to add a stage, and the roadmap in order.
An agent that reads it should not need to guess anything.

## Layout

```
channels/   YAML briefs: audience, format, tone, episode shape
prompts/    prompt templates per stage
pipeline/   research, transcript, analyze, captions, writer, vision, assets, cli
fixtures/   sample channel snapshot, sample episode SRT, sample thumbnails
docs/       how it works, vision pass, feasibility, asking first, guardrails
skills/     the same pipeline as an agent skill (SKILL.md + references)
tests/      stdlib unittest
AGENTS.md   instructions for coding agents picking the repo up
AGENT-TASK.md  fill-in task file to hand an agent with a link
.github/    CI: tests + a full demo run on every push
outputs/    generated artefacts (git-ignored)
```

## Configuration

Copy `.env.example` and fill what you need:

- `YOUTUBE_API_KEY` — live research. Without it, `research`/`kit` read a fixture.
- `LLM_BASE_URL`, `LLM_MODEL`, `LLM_API_KEY` — any OpenAI-compatible endpoint, used by
  `script`. Without them you still get the outline and the per-beat prompts.
- `LLM_VISION_MODEL` — a vision-capable model on the same endpoint, used by `vision` and by
  `kit`'s thumbnail pass. Without it you get metrics and paste-ready prompts.

## Roadmap

- [ ] transcript acquisition for channels you own, through the official captions API
- [ ] thumbnail A/B variants and a text-length checker
- [ ] voiceover stage with per-channel voice settings
- [ ] shot list -> visuals
- [ ] upload metadata pack: title variants, chapters, tags, end screen

## License

MIT — see `LICENSE`.
