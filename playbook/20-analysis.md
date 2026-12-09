# 2 · Decide what AI can carry

```bash
python -m pipeline.cli feasibility --channel "<link>" --transcript episode.srt --out outputs/feasibility
```

The report scores eight production components and prints the phrases that moved the score.
Read it as an argument, not a verdict:

- **AI can do this** (85+): script, narration, graphics, editing. Build them here.
- **AI-assisted** (60-84): generated b-roll, music. Plan for retries and consistency.
- **AI drafts, human finishes** (35-59): presenter, avatars. Accept only if the format
  tolerates a synthetic face.
- **Human required** (under 35): real footage — places, people, events. This is the line the
  whole project turns on.

## The three questions to answer in writing

1. What is the channel's promise, in one sentence that is not the reference's sentence?
2. Which components does the score say the user must supply, and do they agree?
3. What will be visibly different about our version — the angle, the audience, the format,
   the depth? If the answer is "nothing", stop and rethink before producing.

Write these into the project notes:

```bash
python -m pipeline.cli state mark --item script --status missing   # stays missing until written
```

## Then fix the shape

```bash
python -m pipeline.cli outline --topic "<our promise>" --minutes 8 --audience "<who>" --out outputs/outline.md
```

The outline gives beats, seconds, word budgets and one prompt per beat. Change the beats if
the analysis says the reference's rhythm is different — the outline is a plan, not a script.
