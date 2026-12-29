import unittest
from pathlib import Path

from pipeline.feasibility import assess, effort_estimate, guess_minutes, render_report, verdict_line
from pipeline.research import ResearchError, Video, fetch_video, parse_video_ref
from pipeline.transcript import Cue, load_transcript

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures"


class VideoRefTests(unittest.TestCase):
    def test_url_forms(self):
        for ref in (
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            "https://youtu.be/dQw4w9WgXcQ",
            "https://www.youtube.com/shorts/dQw4w9WgXcQ",
            "dQw4w9WgXcQ",
        ):
            self.assertEqual(parse_video_ref(ref), "dQw4w9WgXcQ")

    def test_bad_video_ref(self):
        with self.assertRaises(ResearchError):
            parse_video_ref("https://example.com/nothing")

    def test_video_fixture(self):
        video = fetch_video(str(FIXTURES / "sample-video.json"))
        self.assertIsInstance(video, Video)
        self.assertGreater(video.duration_seconds, 0)


class ScoreTests(unittest.TestCase):
    def setUp(self):
        self.cues = load_transcript(FIXTURES / "sample-episode.srt")

    def test_scripted_explainer_scores_high(self):
        assessment = assess("a scripted explainer", 8.5, cues=self.cues)
        self.assertGreaterEqual(assessment.score, 55)
        self.assertLessEqual(assessment.score, 100)

    def test_footage_language_lowers_the_score(self):
        scripted = assess("explainer", 8.0, cues=self.cues)
        filmed = self.cues + [
            Cue(500.0, 506.0, "We visited the site and the footage from the archive was shot on location."),
            Cue(506.0, 512.0, "In an interview, the engineer told us the pumps were never replaced."),
        ]
        filmed_assessment = assess("reported piece", 8.0, cues=filmed)
        self.assertLess(filmed_assessment.score, scripted.score)
        self.assertTrue(any("footage" in signal for signal in filmed_assessment.signals))

    def test_component_verdicts_are_labelled(self):
        assessment = assess("x", 5.0, cues=self.cues)
        verdicts = {component.verdict for component in assessment.components}
        self.assertIn("AI can do this", verdicts)
        self.assertIn("human required", verdicts)

    def test_effort_rows_sorted(self):
        rows = effort_estimate(assess("x", 5.0, cues=self.cues))
        self.assertTrue(rows)
        self.assertEqual(rows, sorted(rows, key=lambda row: row[1], reverse=True))

    def test_verdict_bands(self):
        self.assertIn("Mostly AI-producible", verdict_line(80))
        self.assertIn("Needs real production", verdict_line(20))

    def test_minutes_prefers_transcript(self):
        video = Video(id="x", title="t", duration_seconds=600)
        self.assertAlmostEqual(guess_minutes(self.cues, video), (self.cues[-1].end - self.cues[0].start) / 60)
        self.assertEqual(guess_minutes(None, video), 10.0)

    def test_report_states_its_limits(self):
        report = render_report(assess("x", 5.0, cues=self.cues), link="https://youtu.be/x")
        self.assertIn("no video frames were watched", report)
        self.assertIn("Component by component", report)
        self.assertIn("not a legal opinion", report)


if __name__ == "__main__":
    unittest.main()
