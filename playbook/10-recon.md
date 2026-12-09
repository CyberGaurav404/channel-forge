# 1 · Read the reference

Goal: understand the channel and the episode without touching a single frame of anyone's video.

## Channel

```bash
export YOUTUBE_API_KEY=...            # https://console.cloud.google.com/apis/credentials
python -m pipeline.cli research --channel "<link>" --out outputs/research
python -m pipeline.cli vision   --channel "<link>" --out outputs/vision
```

Read, in this order:

1. `channel-report.md` — description, subscriber and view numbers, average length, and the
   **title patterns**: average words, how many carry a number, how many are questions, most
   used words. That is the channel's promise in one table.
2. `vision-report.md` — brightness, contrast, saturation, palette, base tone; with a vision
   model, the on-screen text and composition of each thumbnail.
3. `contact-sheet.jpg` — look at it yourself if you have vision. Numbers describe a look;
   they do not replace seeing it.

## Episode

Metadata (title, description, length, views) comes from the Data API:

```bash
python -m pipeline.cli feasibility --video "<link>" --out outputs/feasibility
```

The transcript is the part that matters, and it comes from **one of two places**:

- a subtitle file the user provides — their own upload, a creator who shared it, or a
  licensed transcript service;
- the file `ingest` fetched, when the user stated a right to it:

  ```bash
  python -m pipeline.cli ingest --url "<link>" --rights own --note "my channel" --out media
  python -m pipeline.cli inspect --video media/<id>.mp4 --every 5
  python -m pipeline.cli analyze --transcript media/<id>.en.srt
  ```

  Read `rights.json` before using anything from it, and check the licence the source reports.

```bash
python -m pipeline.cli analyze --transcript episode.srt --title "<title>" --out outputs/analysis.md
```

Then read: the hook (first 15 s), the sections with their lengths, the recurring terms, the
pace in words per minute. That is the format DNA.

## What you must not do

Do not download the reference video, and do not scrape the page. If the user wants a
transcript and has no file, say what you need from them — an export from their own account, a
shared subtitle file, or permission to use their own recording. That is a two-line ask, not a
technical obstacle to route around.
