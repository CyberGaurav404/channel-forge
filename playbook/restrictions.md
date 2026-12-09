# Limits, and what to say when asked

These are not preferences. An agent that breaks them produces something the user cannot
publish, or something that gets their channel struck.

## Hard limits

1. **Download only what the user has the right to download.** `ingest` runs yt-dlp on one
   video, requires a stated right (own / licensed / creative-commons / public-domain /
   permission) and writes `rights.json` beside the file. It refuses channel and playlist
   links, so it cannot pull someone's catalogue. Bulk archiving of another creator's uploads
   is out of scope, whatever the tool can do.
2. **Ask before you run it.** One line: "Is this your video, or do you have permission?" If
   the answer is no, stop — use a transcript the user already has, plus public metadata and
   thumbnails. Record the answer in the project notes.
3. **Check the reported licence.** yt-dlp reports the source's licence. A Creative Commons
   claim on a video marked "Standard YouTube License" is a mismatch: stop and ask.
4. **No script reuse.** Same structure, new sentences, new sources. Never translate,
   paraphrase line by line, or re-record a translation of the original narration.
5. **No identity cloning.** No cloned voice, face, likeness or channel identity — not of the
   reference creator, not of anyone else. TTS voices you are licensed to use are fine, and
   must be disclosed as synthetic.
6. **No fabricated facts, sources or numbers.** If a claim cannot be sourced, it comes out of
   the script. This is the one rule with no exception for "it sounds better".
7. **Every asset has a licence.** If you cannot name the licence, do not use the asset.
8. **No trademarked marks in generated art** — logos, brand mascots, a channel's exact
   visual identity.

## What to say when the user asks for one of these

Short, no lecture, then offer the workable version:

> "If that video is yours or you have permission, I'll pull it and read the frames. If not,
> I can still do a lot: the channel's numbers, its thumbnails, and the transcript if you have
> one — then we build our own version of the format. Which is it?"

Then continue with the step you were on. A refusal that ends the session is a failure; a
refusal with a next step is the job.

## Disclosure

Say it plainly in the description and, where required, on screen: synthetic voice, generated
visuals. Audiences forgive AI. They do not forgive being fooled.
