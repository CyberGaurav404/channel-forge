# Asking first

```bash
python -m pipeline.cli interview --link "https://youtu.be/xxxx" --json
```

## Why this exists

Every guess in this pipeline compounds. Guess the topic and the outline is wrong. Guess the
length and every word budget is wrong. Guess "no presenter" and the script reads like a
podcast while the channel is a talking head.

The fix is not a longer questionnaire — it is a shorter one that only asks what changes the
output, in one batch, before any work starts.

## The five that matter

| Question | Default if the human shrugs | Why it changes the output |
|---|---|---|
| What is this episode about? | none — this one decides everything | outline, script, thumbnail headline |
| Who is it for? | curious adults | tone, examples, how much background |
| How long? | 8 minutes | word budget, number of beats |
| Will you appear on camera? | voiceover only | presenter share, script format, feasibility |
| Can you shoot or license footage? | no | the one part AI cannot carry |

Language, transcript availability and cadence are asked only if the first five are already
answered — they matter, but they do not reshape the episode.

## The rules the output carries

- **One batch.** Five questions in a message beat five messages with one question each.
- **Wait.** No outline, no script, no assets until the answers land. Reading public metadata
  and the transcript is fine — it does not depend on them.
- **Defaults are allowed only where the answer cannot change the result.** If a default would
  change the output, the question stays open.
- **Say which default you took.** "You didn't choose a length, so I used 8 minutes" is a
  decision the human can reverse; a silent 8 minutes is not.

## For an agent

`AGENT-TASK.md` puts this at Step 0 and gives the exact command. `AGENTS.md` makes it rule
five: ask in one batch, never a stream, never a guess dressed as a decision.
