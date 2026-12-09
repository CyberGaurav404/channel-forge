# Feasibility: can AI make this video?

```bash
python -m pipeline.cli feasibility --video "https://youtu.be/xxxx" --transcript ep.srt
python -m pipeline.cli feasibility --channel "@somechannel"
```

The question a channel idea actually turns on is not "can AI write a script" — it can — but
**what share of the production is words versus the physical world**. A talking-head explainer
with graphics is mostly words. A report from a flooded town is mostly the world.

## How the score is built

Eight production components, each with a share of the effort and an "AI fit" from 0-100:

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

Score = the weighted mean of AI fit, so 0-100. Bands:

- **75-100** mostly AI-producible
- **55-74** AI-assisted, real shots needed
- **35-54** half AI
- **0-34** needs real production

## What moves the score

The transcript is scanned for language that reveals how the video was made:

- presenter markers ("let me show you", "on screen") raise the on-camera share
- footage markers ("we visited", "archive", "footage from") raise the real-footage share
- interview markers ("told us", "in an interview") do the same
- a fast speaking rate raises the narration share; many sections raise the editing share

Those adjustments are printed under **Signals found**, with the matched phrases, so you can
argue with the number instead of trusting it.

## What it honestly is

A judgement from metadata and transcript. No frames are watched, so anything carried by
camera work, performance or location is invisible to the score — which is exactly why the
real-footage component starts low rather than being discovered later. The report says this
on its face, and prints a rough hours estimate for the parts AI cannot carry.

If you want the visual layer, run `vision` on the thumbnails, or `vision --frames` on frames
you own.
