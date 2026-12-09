import tempfile
import unittest
from pathlib import Path

from pipeline.brief import BriefError, load_brief
from pipeline.plan import build_plan, render_plan

VALID = """
name: test-channel
format: explainer
audience: testers
episode:
  target_minutes: 6
  segments:
    - Hook
    - Body one
    - Body two
    - Takeaway
"""


def write_brief(text: str) -> Path:
    handle = tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False)
    handle.write(text)
    handle.close()
    return Path(handle.name)


class BriefTests(unittest.TestCase):
    def test_loads_valid_brief(self):
        brief = load_brief(write_brief(VALID))
        self.assertEqual(brief.name, "test-channel")
        self.assertEqual(len(brief.episode.segments), 4)

    def test_missing_keys_rejected(self):
        with self.assertRaises(BriefError):
            load_brief(write_brief("name: only-a-name\n"))

    def test_mapping_segment_is_flattened(self):
        brief = load_brief(write_brief(
            "name: c\nformat: f\naudience: a\n"
            "episode:\n  target_minutes: 4\n  segments:\n    - Hook: short\n    - Body\n"
        ))
        self.assertEqual(brief.episode.segments[0], "Hook — short")

    def test_missing_file_rejected(self):
        with self.assertRaises(BriefError):
            load_brief("/nonexistent/brief.yaml")


class PlanTests(unittest.TestCase):
    def test_one_beat_per_segment(self):
        brief = load_brief(write_brief(VALID))
        beats = build_plan(brief)
        self.assertEqual([beat.segment for beat in beats],
                         ["Hook", "Body one", "Body two", "Takeaway"])

    def test_runtime_stays_near_target(self):
        brief = load_brief(write_brief(VALID))
        planned = sum(beat.minutes for beat in build_plan(brief))
        self.assertLessEqual(planned, brief.episode.target_minutes)

    def test_render_mentions_every_segment(self):
        brief = load_brief(write_brief(VALID))
        rendered = render_plan(brief, build_plan(brief))
        for segment in brief.episode.segments:
            self.assertIn(segment, rendered)


if __name__ == "__main__":
    unittest.main()
