# How it works

A channel is a **brief**, not a folder of videos. The brief fixes the things that should not change episode to episode: audience, format, tone, length, segment order, standing constraints.

```
channels/<name>.yaml
        |
        v
  load_brief()  -- validate: required keys, segment list, runtime > 0
        |
        v
  build_plan()  -- spread the runtime across segments, pick a prompt per beat
        |
        v
  render_plan() -- Markdown beat sheet: segment, minutes, words, prompt path
```

## Why a beat sheet first

Scripts drift. A beat sheet locks the shape of the episode before a single line is written, so a model filling each beat has a fixed word budget and a fixed job. It also makes review cheap: you can reject a bad shape in ten seconds instead of after 1,500 words.

## Word budget

`WORDS_PER_MINUTE = 140` in `pipeline/brief.py` — a calm explainer pace. Change it per channel if you speak faster or slower.

## Adding a stage

Each stage is a prompt template plus a function. To add voiceover, for example:

1. add `prompts/voiceover.md`
2. add a `pipeline/voiceover.py` with a function that takes the script text and returns audio
3. call it from `pipeline/cli.py` under a new subcommand

Keep model calls in one adapter module so the provider is swappable.
