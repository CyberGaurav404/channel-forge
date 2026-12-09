# 4 · Produce

Order matters: the words fix the timing, the timing fixes the visuals.

## Script

```bash
python -m pipeline.cli script --topic "<promise>" --minutes 8 --out outputs/script.md   # with LLM_* set
```

Without a model, take `outputs/outline.md`, fill each beat's prompt yourself or in any chat
window, and paste the result into `outputs/script.md`. Either way, the script is **yours**:
new words, sources named inline, nothing paraphrased from the reference.

Read it once out loud. Anything you stumble on, cut.

## Voiceover

Record it, or run TTS on `outputs/script.md`. Keep the file at `outputs/voiceover/vo.mp3`.
Note the duration — it sets the cut.

## Captions

```bash
python -m pipeline.cli captions --script outputs/script.md --out outputs/episode.srt --wpm 150
```

If the real voiceover runs at a different pace, change `--wpm` to match, then check the last
cue against the audio length.

## Stills

One image per beat is enough to start: a graphic, a map, a generated visual, a quote card.
Name them in order: `01.png`, `02.png`, `03.png` — the assembler uses filename order.

## Cut

```bash
python -m pipeline.cli assemble \
  --images outputs/stills --audio outputs/voiceover/vo.mp3 --srt outputs/episode.srt \
  --out outputs/final.mp4 --run
```

Without `--run` it prints the ffmpeg command and writes `timeline.txt` next to the output, so
you can run it anywhere ffmpeg exists. Add `--audio-seconds` if ffprobe is unavailable.

That cut is a slideshow with narration. It is honest, watchable and cheap; motion, zooms and
real b-roll are a later pass, done by editing the same timeline.

## Update state

```bash
python -m pipeline.cli state mark --item script --status done
python -m pipeline.cli state mark --item voiceover --status done
python -m pipeline.cli state mark --item srt --status done
python -m pipeline.cli state mark --item edit --status done
```
