# Instructions for coding agents

You are picking up `channel-forge`, a Python 3.12+ CLI. Read this file first, then
`README.md`, then `docs/architecture.md`. Everything below is expected of you.

## Two entry points

- `AGENTS.md` (this file) — for an agent working inside the repo.
- `skills/channel-forge/SKILL.md` — the same rules packaged as a skill folder, for an agent
  that reads `~/.claude/skills/` or a Codex skills directory. Install with
  `bash install-skill.sh`. If you change a rule here, change it there too: the two must agree.

## Start here

`playbook/README.md` is the order of work; `playbook/restrictions.md` is what you must refuse.
`PROMPT.md` is the prompt a user pastes with two links. Project state lives in
`project/state.json` (`state init/show/mark/next`) — read it before every step and never
regenerate anything marked `have`.

## Ground truth

- Python 3.12+ (3.12 and 3.13 in CI), stdlib + `PyYAML` + `Pillow`. No other runtime
  dependencies. Do not add a framework, a queue, an ORM or a vector database without being
  asked. `yt-dlp` and `imageio-ffmpeg` are optional extras, never requirements.
- Entry point: `python -m pipeline.cli <command>`, or `channel-forge <command>` once installed.
  Every command has `--help`.
- Tests: `python -m unittest discover -s tests -v` (94 tests, must stay green).
- Lint: `ruff check .` (config in `pyproject.toml`).
- Offline first: every network path has a fixture fallback in `fixtures/`. Keep it that way —
  the whole suite must pass with no API keys and no internet.

## Commands that exist

```
interview    what to ask the human before any work starts
plan      brief YAML -> episode beat sheet
feasibility  video/channel -> can AI make it, component by component
research  channel URL/@handle/id -> channel.json + channel-report.md
analyze   .srt/.vtt/.json -> transcript-analysis.md
outline   topic -> beats, word budgets, prompt per beat
script    topic -> written script (needs LLM_* env)
captions  script text -> timed .srt
vision    thumbnails or a frames folder -> contact sheet + metrics + vision reads
brand     name + tagline -> icon, banner, thumbnail, channel description
kit       all of the above in one folder
```

## Non-negotiable rules

1. **Never download video files.** No yt-dlp, no scraping, no `pytube`. The project reads
   public metadata (YouTube Data API), public thumbnails, and subtitle files the user
   supplies. Frames come in via `vision --frames`. If a request needs the video file, the
   answer is no — explain and offer the frames path instead.
2. **No re-uploading, no re-cutting, no identity cloning.** Assets are drawn locally,
   scripts are original, prompts must keep asking for sources inline.
3. **No invented facts.** If a prompt template starts letting the model fill gaps, that is a
   bug: keep the "flag it, don't fill it" line in every writing prompt.
4. **Fixtures stay.** Any new network call needs an offline path, or the tests break for
   everyone without keys.
5. **Ask before building.** `pipeline/interview.py` holds the questions that actually change
   the output. Put them to the human in one batch of at most five, then wait. Never a stream
   of questions, never a guess dressed as a decision.
6. **Small surface.** One module per stage in `pipeline/`, one function per concern, typed
   signatures, docstrings that say *why*.

## How to add a stage

1. New module in `pipeline/` with a pure function that takes data in and returns data out.
2. A prompt template in `prompts/` if a model is involved.
3. Wire it into `pipeline/cli.py` as a subcommand, and into `kit` if it belongs in the
   one-shot run.
4. Fixture + tests in `tests/`. Run the suite. Run the demo:
   `python -m pipeline.cli kit --channel fixtures/sample-channel.json --transcript fixtures/sample-episode.srt --out outputs/kit`
5. Update `README.md` (command table), `docs/architecture.md` (diagram),
   `skills/channel-forge/references/commands.md`, and `CHANGELOG.md` under `Unreleased`.
   `tests/test_skill.py` fails if the skill's reference index and its folder disagree.

## Roadmap, in order

- [ ] official captions API path for channels the user owns (OAuth, `captions.download`)
- [ ] thumbnail A/B variants: generate 3 layouts per headline, score them on the metrics
      already in `vision.local_metrics`, keep the best
- [ ] voiceover stage: per-channel voice settings, duration check against the outline budget
- [ ] shot list -> visuals: turn `prompts/shotlist.md` output into a renderable list
- [ ] upload metadata pack: title variants, chapters from block timings, tags, end screen
- [ ] cost and runtime estimate per episode

## Definition of done

Tests pass offline, the demo `kit` run produces every file, no new dependency without a
reason, and `git log` reads like a sequence of decisions, not "fix".
