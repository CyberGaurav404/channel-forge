# Architecture

```
                       ┌──────────────┐
  channel URL/@handle  │  research    │  YouTube Data API, or a fixture JSON
                       └──────┬───────┘
                              │ Channel (title, stats, videos, tags)
  subtitle file (.srt)  ┌─────▼───────┐
  ────────────────────► │  transcript │  Cue[] (start, end, text)
                        └─────┬───────┘
                              │
                       ┌──────▼───────┐
                       │   analyze    │  stats, hook, sections, keywords, title patterns
                       └──────┬───────┘
                              │ notes
                       ┌──────▼───────┐      ┌──────────────┐
        topic ────────►│   writer     │─────►│  assets      │  icon / banner / thumbnail / description
                       └──────┬───────┘      └──────────────┘
                              │ outline, prompts, optional script
                       ┌──────▼───────┐
        script ───────►│  captions    │  Cue[] -> .srt
                       └──────────────┘
```

## Modules

- `pipeline/research.py` — resolves a URL, `@handle` or channel id, then fetches the channel
  and its recent uploads. Falls back to `fixtures/*.json` when no API key is set, so the
  pipeline is runnable offline and testable without network.
- `pipeline/transcript.py` — SRT, VTT and JSON (including YouTube `json3`) into `Cue`
  objects, and back out to SRT.
- `pipeline/analyze.py` — the part that earns its keep: length, words per minute, the first
  15 seconds, section boundaries from pauses, recurring terms, and title patterns across
  the channel's uploads.
- `pipeline/writer.py` — builds an outline with fixed word budgets and one prompt per beat.
  If `LLM_BASE_URL`/`LLM_MODEL` are set, `write_script()` fills the prose through an
  OpenAI-compatible `/chat/completions` call.
- `pipeline/captions.py` — splits a script into caption-sized chunks (84 characters, two
  lines) and times them at a speaking rate, with a one-second floor per caption.
- `pipeline/vision.py` — fetches public thumbnails (or reads a folder of frames), computes
  brightness/contrast/saturation/detail/palette without any model, builds a numbered contact
  sheet, and — when `LLM_VISION_MODEL` is set — asks a vision model for the read: on-screen
  text, faces, composition, the promise, and the principle to reuse.
- `pipeline/assets.py` — draws the icon, banner and thumbnail with Pillow. The banner keeps
  all text inside the 1546×423 safe area so it survives every device crop.
- `pipeline/brief.py`, `pipeline/plan.py` — the earlier brief -> beat sheet path, still used
  by `plan`.

## Design choices

**Two sources of truth, not one.** Metadata says what the audience rewards; the transcript
says how the format is built. Neither is copied — the outline is generated from the shape,
not the sentences.

**Fixtures everywhere.** Every stage that would touch the network has an offline path, so
tests run in a second and the repo works without keys.

**One adapter for the model.** `writer.complete()` is the only network call in the writing
path, so swapping providers is a one-function change.

**No video files.** See `guardrails.md`.
