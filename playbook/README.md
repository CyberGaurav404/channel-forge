# Playbook: from a link to a finished channel

This is the order of work. Each step is a file here, and each one ends with something you
can check. An agent with a terminal and vision can run the whole thing; a human can run it
by hand with the same commands.

| # | Step | File | Ends with |
|---|------|------|-----------|
| 0 | Ask, and inventory what exists | `00-ask.md` | a filled `project/state.json` |
| 1 | Read the reference | `10-recon.md` | channel report, transcript analysis, thumbnail read |
| 2 | Decide what AI can carry | `20-analysis.md` | feasibility report |
| 3 | Plan the assets | `30-assets.md` | an asset list with a source for each |
| 4 | Produce | `40-produce.md` | script, voiceover, stills, cut, captions |
| 5 | Package | `50-package.md` | name, icon, banner, thumbnail, metadata |
| — | Limits | `restrictions.md`, `policy.md` | read before step 3 |
| — | Gates | `gates.md` | how to stop and report at every step |
| — | Style card | `style-card.md` | the format, on one page |

## Two ways to get a transcript

- the user gives you a subtitle file: `analyze --transcript ep.srt`
- the user has the right to the video: `ingest --url "<link>" --rights own --note "my channel"`
  then `inspect --video media/<id>.mp4` for frames, and `analyze` on the `.srt` yt-dlp wrote

`ingest` takes **one video**, refuses channel and playlist links, and writes `rights.json`
next to the file. If the right is not the user's to give, the answer is the transcript they
already have.

## The state file is the spine

```bash
python -m pipeline.cli state init --channel "<link>" --topic "<topic>" --have "icon,banner"
python -m pipeline.cli state show
python -m pipeline.cli state mark --item thumbnail --status have
python -m pipeline.cli state next
```

Every step reads it before acting. `have` means the user already made it — never regenerate,
never overwrite. `done` means this run made it — skip on a re-run. If a step is about to
touch something marked `have`, that is a bug, not an optimisation.

## What "recreate" means here

The **format**, not the file. Same promise, same rhythm, same visual grammar; new words, new
sources, new assets. Anything closer than that is a copyright and platform problem, and it
is also worse work: a copy of a video that worked in March does not work in November.
