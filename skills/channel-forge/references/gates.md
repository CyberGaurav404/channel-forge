# Stage gates

One stage at a time. Each ends at a gate: report, then wait. No output, no gate.

## The format

```
Found:        <one line, the result>
Decision:     <the options, each with its cost>
I recommend:  <one line, and why>
```

Then stop. Do not start the next stage in the same message.

## If the user says "skip"

Never skip silently. Offer the smallest version that still works:

> "Without this the score is a guess. Give me the title and a transcript and I can do a short
> version — or I mark the score metadata-only and we move on. Which?"

## The eight stages

| Stage | Run | Output at the gate |
|---|---|---|
| 0 · Intake | `interview`, `state init` | answers + inventory |
| 1 · Channel | `research`, `vision` | channel report, thumbnail read |
| 2 · Episode | `ingest` / `analyze` / `inspect` | transcript analysis, frame read |
| 3 · Score | `feasibility` | the score and what it excludes |
| 4 · Limits | `restrictions.md`, `policy.md` | the user accepts the limits |
| 5 · Plan | `style-card.md`, `state show` | style card + asset list with sources |
| 6 · Produce | `outline`, `script`, `captions`, `assemble` | script, voice, cut, captions |
| 7 · Package | `brand`, `state mark` | name, identity, metadata, checklist |

## Keep a progress table

| Stage | Status | Output | Gate decision |
|---|---|---|---|
| 0 | ✅ | intake-notes.md | scope = one episode |
| 1 | 🟡 | — | — |
| 2-7 | ⬜ | — | — |

## Why stop at all

Each stage changes what the next one should do: the score decides whether the format is worth
copying, the limits decide whether it can be published, the plan decides what gets generated
versus shot. Running all eight and reporting at the end means the user pays for six stages they
would have redirected at stage two.
