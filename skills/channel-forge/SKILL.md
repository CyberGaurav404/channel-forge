---
name: channel-forge
description: "Use when the user gives a YouTube channel or video link and wants to understand it and build an original version of its format: channel research from the Data API, transcript and frame analysis, an AI-feasibility score with per-component verdicts, thumbnail and frame vision reads, a style card, an episode script with timed SRT captions, an ffmpeg assembly, and channel branding (name, icon, banner, thumbnail, description). Also use for 'can AI make this video', 'recreate this channel', 'analyse this channel', 'make me a thumbnail/banner/icon for my channel', 'transcript se script banao', or when a repo or zip called channel-forge is handed over with a link. Covers the questions to ask before starting, the stage gates, and the hard limits: one-video-at-a-time ingest with a stated right, no bulk downloading, no script reuse, no voice or face cloning."
---

# channel-forge

A CLI plus a playbook for turning one channel into a new, original channel in the same format.
Everything it produces is original: the reference gives the **shape**, never the material.

## Install and verify

```bash
git clone <repo> channel-forge && cd channel-forge
pip install -r requirements.txt -r requirements-media.txt
python -m unittest discover -s tests -v      # must pass before you change anything
bash skills/channel-forge/scripts/check-env.sh
```

Optional keys (each unlocks one stage, nothing breaks without them):

- `YOUTUBE_API_KEY` — live channel research; without it, `research` reads a fixture.
- `LLM_BASE_URL` + `LLM_MODEL` + `LLM_API_KEY` — script writing.
- `LLM_VISION_MODEL` — thumbnail and frame reads.

## How to run it

Eight stages, one at a time, each ending at a gate: report, then wait. Full rules in
[references/gates.md](references/gates.md).

| Stage | Command | Output |
|---|---|---|
| 0 · Ask | `interview --link <url>` then `state init` | the answers and the inventory |
| 1 · Channel | `research --channel <url>`, `vision --channel <url>` | channel report, thumbnail read |
| 2 · Episode | `ingest --url <url> --rights own`, `inspect --video f.mp4`, `analyze --transcript f.srt` | transcript and frame analysis |
| 3 · Score | `feasibility --channel <url> --transcript f.srt` | score /100 and what it excludes |
| 4 · Limits | read [references/restrictions.md](references/restrictions.md) | the user accepts the limits |
| 5 · Plan | `state show` + [references/style-card.md](references/style-card.md) | style card, asset list with sources |
| 6 · Produce | `outline`, `script`, `captions`, `assemble` | script, voiceover, cut, captions |
| 7 · Package | `brand --name ...` | name, icon, banner, thumbnail, description |

Every command is listed with its flags in [references/commands.md](references/commands.md).

## The state file is the contract

```bash
python -m pipeline.cli state init --channel "<url>" --topic "<topic>" --have "icon,banner"
python -m pipeline.cli state show
python -m pipeline.cli state mark --item thumbnail --status have
python -m pipeline.cli state next
```

`missing` = build it · `have` = the user already made it, never regenerate or overwrite ·
`done` = this run made it, skip on a re-run. Read the state before every stage.

## Ask before you build

`interview` returns at most five questions, in priority order, each with a default: topic
(no default — it decides everything), audience, length, on-camera or not, and whether the
user can shoot or license real footage. Ask them **in one message**, then stop. Language,
transcript and cadence follow only if those five are already answered.

## Limits that do not bend

1. **One video at a time, with a stated right.** `ingest` runs yt-dlp on a single video, needs
   `own` / `licensed` / `creative-commons` / `public-domain` / `permission`, and writes
   `rights.json`. Channel and playlist URLs are refused. Never add bulk or catalogue modes,
   cookies, geo workarounds or DRM paths.
2. **No script reuse.** Same structure, new sentences, new sources, sources named on screen.
3. **No identity cloning** — voice, face, name, logo, catchphrase. TTS voices you are licensed
   to use, disclosed as synthetic.
4. **No invented facts.** A claim without a source comes out of the script.
5. **Every asset has a licence**, written in `credits.md`.

What to say when the user asks for something on that list, in
[references/restrictions.md](references/restrictions.md).

## What each output is worth

- `feasibility` scores eight production components and prints the transcript phrases that
  moved the score. It judges from metadata and transcript; it has not watched the video, and
  says so. Read [references/feasibility.md](references/feasibility.md) before quoting a number.
- `vision` gives colour and layout numbers without any model, and semantic reads with one.
- `brand` draws real PNGs at the sizes YouTube needs (800×800, 2560×1440 with a 1546×423 safe
  area, 1280×720).
- `assemble` writes an ffmpeg command and, with `--run`, the file.

## References

| File | Read when |
|---|---|
| [commands.md](references/commands.md) | you need an exact flag |
| [gates.md](references/gates.md) | before starting stage 0 |
| [feasibility.md](references/feasibility.md) | before quoting a score |
| [style-card.md](references/style-card.md) | at stage 5 |
| [restrictions.md](references/restrictions.md) | at stage 4, and whenever a request feels close to a limit |
| [policy.md](references/policy.md) | before the user publishes |
| [assets.md](references/assets.md) | when choosing generated versus licensed material |

## What you hand back

The files from each stage, and five lines in chat: the score and its verdict, the two
components AI cannot carry, what the user must shoot or license, the channel's visual pattern
in one sentence, and anything you refused.
