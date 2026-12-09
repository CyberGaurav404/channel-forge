# Stage gates

Eight stages. One at a time. Each ends at a **gate**: you stop, report, and wait for a
decision. A stage without a written output does not pass its gate.

## The gate format

Every gate answers exactly three things, in this shape:

```
Found:        <one line, the result>
Decision:     <the options, each with its cost>
I recommend:  <one line, and why>
```

Then stop. Do not start the next stage in the same message.

## If the user says "skip"

Do not skip silently. Answer with the smallest version that still works:

> "Without this the score is a guess. Give me the video title and its transcript and I can do
> a short version. Or skip it and I will mark the score as metadata-only."

A blind skip is a failure; a reduced version with its limits written down is fine.

## The eight stages

| Stage | Read | Run | Output at the gate |
|---|---|---|---|
| 0 · Intake | `00-ask.md` | `interview`, `state init` | the answers + the inventory |
| 1 · Channel | `10-recon.md` | `research`, `vision` | channel report + thumbnail read |
| 2 · Episode | `10-recon.md` | `ingest` (rights), `analyze`, `inspect` | transcript analysis + frame read |
| 3 · Score | `20-analysis.md` | `feasibility` | the score and what it excludes |
| 4 · Limits | `restrictions.md`, `policy.md` | — | the user accepts the limits |
| 5 · Plan | `30-assets.md`, `style-card.md` | `state show` | style card + asset list with sources |
| 6 · Produce | `40-produce.md` | `outline`, `script`, `captions`, `assemble` | script, voice, cut, captions |
| 7 · Package | `50-package.md` | `brand`, `state mark` | name, identity, metadata, checklist |

## Progress table

Keep this current, in the project notes:

| Stage | Status | Output | Gate decision |
|---|---|---|---|
| 0 | ✅ | intake-notes.md | scope = one episode |
| 1 | 🟡 running | — | — |
| 2-7 | ⬜ | — | — |

## Why gates, and not one long run

Every stage here changes what the next one should do: the score decides whether the format is
worth copying at all, the limits decide whether the user can even publish, the plan decides
what gets generated versus shot. Running all eight and reporting at the end means the user
pays for six stages they would have redirected at stage two.
