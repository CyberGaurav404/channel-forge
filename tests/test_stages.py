import tempfile
import unittest
from pathlib import Path

from pipeline.analyze import find_blocks, hook_text, keywords, title_patterns, transcript_stats
from pipeline.assets import brand_description, make_icon, make_thumbnail
from pipeline.captions import chunk_text, script_to_cues
from pipeline.research import (
    Channel,
    ResearchError,
    fetch_channel,
    parse_channel_ref,
    parse_duration,
)
from pipeline.transcript import Cue, load_transcript, parse_subtitles, render_srt
from pipeline.writer import build_outline, render_outline

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures"


class ResearchTests(unittest.TestCase):
    def test_channel_ref_forms(self):
        self.assertEqual(parse_channel_ref("https://www.youtube.com/@quietexplainer"), {"forHandle": "@quietexplainer"})
        self.assertEqual(parse_channel_ref("@quietexplainer"), {"forHandle": "@quietexplainer"})
        self.assertEqual(parse_channel_ref("UC" + "a" * 22), {"id": "UC" + "a" * 22})
        self.assertEqual(
            parse_channel_ref("youtube.com/channel/UCabc123"), {"id": "UCabc123"}
        )

    def test_bad_ref_rejected(self):
        with self.assertRaises(ResearchError):
            parse_channel_ref("not a channel")

    def test_duration_parsing(self):
        self.assertEqual(parse_duration("PT1H2M3S"), 3723)
        self.assertEqual(parse_duration("PT8M30S"), 510)
        self.assertEqual(parse_duration("garbage"), 0)

    def test_fixture_channel_loads(self):
        channel = fetch_channel(str(FIXTURES / "sample-channel.json"))
        self.assertIsInstance(channel, Channel)
        self.assertEqual(channel.title, "The Quiet Explainer")
        self.assertTrue(channel.videos)
        self.assertGreater(channel.average_minutes, 0)


class TranscriptTests(unittest.TestCase):
    def test_parse_srt_file(self):
        cues = load_transcript(FIXTURES / "sample-episode.srt")
        self.assertEqual(len(cues), 23)
        self.assertEqual(cues[0].start, 0.0)
        self.assertIn("running out of cheap water", cues[0].text)

    def test_vtt_and_html_tags(self):
        text = "WEBVTT\n\n00:00:01.000 --> 00:00:03.000\n<i>hello</i> there\n"
        cues = parse_subtitles(text)
        self.assertEqual(cues[0].text, "hello there")
        self.assertEqual(cues[0].start, 1.0)

    def test_render_round_trip(self):
        cues = [Cue(0.0, 1.5, "one"), Cue(1.5, 3.0, "two")]
        again = parse_subtitles(render_srt(cues))
        self.assertEqual([cue.text for cue in again], ["one", "two"])
        self.assertAlmostEqual(again[1].start, 1.5, places=2)


class AnalyzeTests(unittest.TestCase):
    def setUp(self):
        self.cues = load_transcript(FIXTURES / "sample-episode.srt")

    def test_stats(self):
        stats = transcript_stats(self.cues)
        self.assertEqual(stats["cues"], 23)
        self.assertGreater(stats["words_per_minute"], 100)

    def test_hook_uses_first_seconds(self):
        hook = hook_text(self.cues, seconds=10)
        self.assertTrue(hook.startswith("Your city is not running out of water"))
        self.assertIn("cheap water", hook)
        # this line starts at 14.8 s, outside the 10 s window
        self.assertNotIn("drought problem", hook)

    def test_blocks_are_ordered_and_bounded(self):
        blocks = find_blocks(self.cues)
        self.assertGreaterEqual(len(blocks), 2)
        for block in blocks:
            self.assertLessEqual(block.seconds, 60)

    def test_keywords_skip_stopwords(self):
        found = dict(keywords("the water the city water and water pipes", limit=5))
        self.assertIn("water", found)
        self.assertNotIn("the", found)

    def test_title_patterns(self):
        patterns = title_patterns(["Why Water Fails", "The 3 Numbers Behind Rent"])
        self.assertEqual(patterns["count"], 2)
        self.assertEqual(patterns["with_number"], 1)


class CaptionTests(unittest.TestCase):
    def test_chunks_respect_length(self):
        text = "This is a long sentence that keeps going, and going, with more words than a caption should hold at once."
        for chunk in chunk_text(text, max_chars=60):
            self.assertLessEqual(len(chunk), 60)

    def test_cues_are_sequential_and_positive(self):
        cues = script_to_cues("One two three. Four five six seven eight nine ten.", words_per_minute=150)
        self.assertGreater(len(cues), 0)
        for index, cue in enumerate(cues):
            self.assertGreaterEqual(cue.end - cue.start, 1.0)
            if index:
                self.assertAlmostEqual(cue.start, cues[index - 1].end, places=3)


class AssetTests(unittest.TestCase):
    def test_icon_and_thumbnail_sizes(self):
        with tempfile.TemporaryDirectory() as folder:
            icon = make_icon(Path(folder) / "icon.png", "The Quiet Explainer")
            thumb = make_thumbnail(Path(folder) / "thumb.png", "Why your city is out of water", "explained")
            from PIL import Image

            self.assertEqual(Image.open(icon).size, (800, 800))
            self.assertEqual(Image.open(thumb).size, (1280, 720))

    def test_description_mentions_channel(self):
        text = brand_description("The Quiet Explainer", "One idea per episode", ["water", "cities"])
        self.assertIn("The Quiet Explainer", text)
        self.assertIn("water", text)


class OutlineTests(unittest.TestCase):
    def test_outline_budget(self):
        outline = build_outline("Water in cities", target_minutes=8)
        self.assertEqual(len(outline.beats), 6)
        self.assertLessEqual(sum(beat.seconds for beat in outline.beats), 8 * 60)
        self.assertIn("Hook", render_outline(outline))


if __name__ == "__main__":
    unittest.main()
