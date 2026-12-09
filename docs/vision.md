# The vision pass

`vision` looks at the pictures, not the words.

```bash
python -m pipeline.cli vision --channel "@somechannel" --limit 6
python -m pipeline.cli vision --frames frames/ --out outputs/frames
```

Two inputs, on purpose:

- **`--channel`** reads the channel's public **thumbnails** from `i.ytimg.com`. A thumbnail is
  a public image the channel publishes to earn clicks; reading it is the same as looking at
  the channel page.
- **`--frames <dir>`** reads frames you supply — from your own episodes, or footage you are
  licensed to use. The pipeline never downloads a video file.

## Two layers

**Layer 1, no model needed.** For every image:

| Number | What it tells you |
|---|---|
| brightness (0-255) | dark-and-moody vs bright-and-flat |
| contrast | how hard the subject separates from the background |
| saturation | muted vs shouty colour |
| detail | edge density — a clean thumbnail scores low, a busy one high |
| palette | top 5 colours with share, and a share-weighted base tone for the set |

This is enough to answer "does this channel run dark, high-contrast thumbnails with two
colours and one subject?" — which is the question worth copying.

**Layer 2, with a vision model.** Set `LLM_BASE_URL` and `LLM_VISION_MODEL` (any
OpenAI-compatible endpoint that accepts images) and each image is sent with a fixed prompt
that asks for on-screen text, faces and expression, subject, colours, where the eye lands,
the promise being made, and the principle to reuse.

Without a model, `vision-prompts.md` holds the same prompt for each image, so you can run
them by hand in any vision tool.

## What comes out

```
outputs/vision/
  contact-sheet.jpg     every image in one grid, numbered
  vision-report.md      metrics table, "what repeats", then image by image
  vision-prompts.md     the prompt per image (offline path)
  thumbnails/*.jpg      the images that were read
```

## Why it is built this way

Copying a thumbnail is both a copyright problem and a strategy mistake: the goal is the
*pattern* — dark background, one face, three words, an accent bar — not the artwork. The
report says this in as many words, and the model prompt asks for the principle, never the
picture.
