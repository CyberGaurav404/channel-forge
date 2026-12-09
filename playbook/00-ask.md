# 0 · Ask, then take inventory

Two things happen before any analysis: you ask, and you record what already exists.

## Ask

```bash
python -m pipeline.cli interview --link "<link>" --json
```

Put every question in **one** message and stop. Five at most. Wait for answers.

## Inventory

Ask one more thing, as a checklist rather than a question:

> Which of these do you already have? name · channel description · icon · banner · episode
> thumbnail · script · voiceover · captions · footage

Record the answers:

```bash
python -m pipeline.cli state init \
  --channel "<link>" --topic "<answer>" --minutes 8 --language en-IN \
  --on-camera "voiceover only" --footage "no" \
  --have "name,icon,banner"
python -m pipeline.cli state show
```

From now on, every step starts with `state show` and skips anything marked `have` or `done`.

## Why the inventory is not optional

Regenerating a banner the user paid a designer for is the fastest way to lose their trust, and
an agent that overwrites files it did not create is a hazard. The state file is the contract:
`have` is read-only for the rest of the project.
