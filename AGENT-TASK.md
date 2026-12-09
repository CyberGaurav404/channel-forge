# Task file: hand this to a coding agent

Fill the three placeholders, then paste this whole file into Codex / Claude Code / Cursor.

```
REPO:        {{REPO_URL}}
CHANNEL:     {{CHANNEL_OR_VIDEO_URL}}
TRANSCRIPT:  {{TRANSCRIPT_FILE_OR_LEAVE_BLANK}}
```

---

## What you are doing

Read `playbook/README.md` first: it is the order of work, and `playbook/restrictions.md` is
what you must refuse. This file is the contract for what you hand back.

Decide whether the channel or video above can be made with AI, and how far. Then hand back
a report plus the assets needed to start an **original** channel in the same format.

## Step 0 — ask, don't guess

```bash
python -m pipeline.cli interview --link "{{CHANNEL_OR_VIDEO_URL}}" --json
```

Put every question that returns to the human **in one batch**, then stop and wait for the
answers. At most five, no follow-up rounds unless an answer genuinely opens something new.
If the human says "you decide", take the default listed with that question and say which
default you took.

Do not start the outline, the script or the assets before the answers arrive. Reading public
metadata and the transcript is fine — that work does not depend on them.

## Setup

```bash
git clone {{REPO_URL}} && cd channel-forge
pip install -r requirements.txt
python -m unittest discover -s tests -v      # must pass before you change anything
```

Read `AGENTS.md` for the rules of this repo. Two of them decide most questions: never
download video files, never reproduce another creator's script.

## Step 1 — is it AI-makeable?

If a transcript file was given:

```bash
python -m pipeline.cli feasibility --video "{{CHANNEL_OR_VIDEO_URL}}" \
  --transcript "{{TRANSCRIPT_FILE_OR_LEAVE_BLANK}}" --out outputs/feasibility
```

If the input is a channel:

```bash
python -m pipeline.cli feasibility --channel "{{CHANNEL_OR_VIDEO_URL}}" --out outputs/feasibility
```

No transcript? Run it anyway for the metadata read, and say in your answer that the score
is metadata-only. Do **not** fetch the transcript by downloading the video.

## Step 2 — read the format

```bash
python -m pipeline.cli research --channel "{{CHANNEL_OR_VIDEO_URL}}" --out outputs/research
python -m pipeline.cli vision   --channel "{{CHANNEL_OR_VIDEO_URL}}" --out outputs/vision
```

`vision` reads public thumbnails: brightness, contrast, palette, and — if `LLM_VISION_MODEL`
is set — on-screen text and composition. If no model is configured, use
`outputs/vision/vision-prompts.md` yourself or report the metrics only.

## Step 3 — build the original version

```bash
python -m pipeline.cli outline --topic "<the promise, in your own words>" --minutes 8 \
  --out outputs/outline.md
python -m pipeline.cli brand --name "<new channel name>" \
  --tagline "<one line>" --headline "<thumbnail headline>" --out outputs/brand
python -m pipeline.cli captions --script script.txt --out outputs/episode.srt
```

Write the script from your own research across several sources. The reference video gives
you the shape, never the sentences.

## What to hand back

1. `outputs/feasibility/feasibility-report.md` — the score and the component table.
2. A five-line answer in chat:
   - Score and verdict line, copied from the report.
   - The two components AI cannot carry, and what they need instead.
   - What you would shoot or license, if anything.
   - The channel's visual pattern in one sentence (from `vision-report.md`).
   - The one thing you refused to do, if any.
3. The files from steps 2 and 3, paths listed.

## Rules

- No video download, no `yt-dlp`, no scraping. Thumbnails and the Data API only.
- No paraphrasing the reference script. Same structure, new words, new sources.
- No cloned voice, face or channel identity.
- Every number in the script gets a source line.
- If a step needs an API key you do not have (`YOUTUBE_API_KEY`, `LLM_*`), say so and
  continue with the offline fixture path — do not silently fake the result.
