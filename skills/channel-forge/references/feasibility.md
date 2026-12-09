# Feasibility: can AI make this video?

```bash
python -m pipeline.cli feasibility --video "<url>" --transcript ep.srt
python -m pipeline.cli feasibility --channel "<url>"
```

The question is not "can AI write a script" — it can. It is **what share of the production is
words, and what share is the physical world**.

## The eight components

| Component | Share | AI fit |
|---|---|---|
| Research and script | 18% | 95 |
| Narration | 15% | 90 |
| On-camera presenter | 12% | 45 |
| Graphics and on-screen text | 12% | 90 |
| Generated b-roll | 14% | 65 |
| Real footage: places, people, events | 16% | 10 |
| Music and sound | 6% | 75 |
| Editing and assembly | 7% | 65 |

Score = weighted mean of AI fit. Bands: 75+ mostly AI-producible · 55-74 AI-assisted ·
35-54 half AI · under 35 needs real production.

## What moves it

The transcript is scanned for how the video was made: presenter markers ("let me show you")
raise the on-camera share; footage markers ("we visited", "archive") and interview markers
("told us") raise the real-footage share; a fast speaking rate raises narration; many sections
raise editing. The matched phrases are printed, so the number can be argued with.

## Say this when you quote it

"It judges from metadata and transcript — no frames were watched, so anything carried by
camera work, performance or location is invisible to the score. Real footage starts at 10 for
exactly that reason."
