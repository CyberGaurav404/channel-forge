# Limits, and what to say

## Hard limits

1. **One video at a time, with a stated right.** `ingest` needs `own`, `licensed`,
   `creative-commons`, `public-domain` or `permission`, and writes `rights.json` beside the
   file. Channel and playlist URLs are refused, so it cannot pull a catalogue. No bulk modes,
   no cookies, no geo workarounds, no DRM paths.
2. **Ask before you run it.** One line: "Is this your video, or do you have permission?" If
   the answer is no, stop — use a transcript the user already has plus public metadata and
   thumbnails. Record the answer in the project notes.
3. **Check the reported licence.** yt-dlp reports the source's licence. A Creative Commons
   claim on a video marked "Standard YouTube License" is a mismatch: stop and ask.
4. **No script reuse.** Same structure, new sentences, new sources. Never translate or
   paraphrase line by line.
5. **No identity cloning** — voice, face, likeness, name, logo, catchphrase. Licensed TTS
   voices are fine and must be disclosed as synthetic.
6. **No fabricated facts, sources or numbers.** A claim without a source comes out.
7. **Every asset has a licence**, recorded in `credits.md`. Cannot name it, cannot use it.
8. **No trademarked marks in generated art.**

## What to say when asked for one of these

Short, no lecture, then the workable version:

> "If that video is yours or you have permission, I'll pull it and read the frames. If not, I
> can still do a lot: the channel's numbers, its thumbnails, and the transcript if you have
> one — then we build our own version of the format. Which is it?"

A refusal that ends the session is a failure. A refusal with a next step is the job.
