import tempfile
import unittest
from pathlib import Path

from pipeline.state import (
    DELIVERABLES,
    StateError,
    load,
    new_project,
    next_step,
    render,
    save,
)


class ProjectTests(unittest.TestCase):
    def test_everything_starts_missing(self):
        project = new_project(topic="water")
        self.assertTrue(all(project.status(key) == "missing" for key, _, _ in DELIVERABLES))
        self.assertEqual(len(project.remaining()), len(DELIVERABLES))

    def test_mark_have_removes_from_remaining(self):
        project = new_project()
        project.mark("icon", "have")
        keys = [key for key, _, _ in project.remaining()]
        self.assertNotIn("icon", keys)
        self.assertIn("banner", keys)

    def test_unknown_item_rejected(self):
        with self.assertRaises(StateError):
            new_project().mark("logo", "have")

    def test_unknown_status_rejected(self):
        with self.assertRaises(StateError):
            new_project().mark("icon", "maybe")

    def test_round_trip(self):
        project = new_project(channel_link="https://youtube.com/@x", topic="t", minutes=6)
        project.mark("name", "have")
        project.mark("script", "done")
        with tempfile.TemporaryDirectory() as folder:
            path = save(project, Path(folder) / "state.json")
            again = load(path)
        self.assertEqual(again.minutes, 6)
        self.assertEqual(again.status("name"), "have")
        self.assertEqual(again.status("script"), "done")

    def test_missing_file_rejected(self):
        with self.assertRaises(StateError):
            load("/nonexistent/state.json")

    def test_render_separates_todo_from_leave_alone(self):
        project = new_project(topic="water")
        project.mark("icon", "have")
        text = render(project)
        self.assertIn("## Still to do", text)
        self.assertIn("## Leave alone", text)
        self.assertIn("icon", text)
        self.assertIn("never regenerate", text)

    def test_next_step_names_first_missing(self):
        project = new_project()
        self.assertIn("Channel name", next_step(project))
        for key, _, _ in DELIVERABLES:
            project.mark(key, "done")
        self.assertIn("Everything is accounted for", next_step(project))


if __name__ == "__main__":
    unittest.main()
