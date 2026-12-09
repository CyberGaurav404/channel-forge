# 5 · Package the channel

Everything here is drawn locally, so nothing depends on an image model.

## Name

Three rules: it says what the channel is about, it is easy to say out loud, and it does not
borrow another channel's name. Test it as a sentence: "Hey, have you seen ___?" — if you have
to spell it, it is the wrong name.

## Identity

```bash
python -m pipeline.cli brand \
  --name "<channel name>" --tagline "<one line>" --headline "<episode thumbnail headline>" \
  --kicker "explained" --keywords "cities,water,data" --out outputs/brand
```

| File | Where it goes |
|---|---|
| `icon-800.png` | channel icon, 800×800, cropped to a circle — keep the mark centred |
| `banner-2560x1440.png` | channel banner; all text stays inside the 1546×423 safe area |
| `thumbnail-1280x720.png` | episode thumbnail; three words maximum at phone size |
| `channel-description.txt` | About text, paste as-is then edit the email |

Check the thumbnail at 20% size before you accept it: if the headline is unreadable there, it
is unreadable in a feed.

## Metadata

- **Title** — one promise, under 60 characters, no clickbait the video does not pay off.
- **Description** — first two lines carry the hook, then sources with dates, then chapters.
- **Chapters** — the section timings are already in `outputs/analysis.md` for the reference;
  for your cut, use the beat timings from `outputs/outline.md`.
- **Tags** — the channel's own tags from `channel-report.md`, not another channel's.

## Upload checklist

- [ ] Title under 60 characters, promise matches the video
- [ ] Thumbnail readable at phone size, no borrowed artwork
- [ ] Description: hook, sources, chapters
- [ ] Captions uploaded (`.srt`), checked against the audio
- [ ] Synthetic media disclosed where required
- [ ] Credits file kept: every stock item, licence, link
