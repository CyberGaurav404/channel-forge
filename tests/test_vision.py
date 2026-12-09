import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from PIL import Image

from pipeline.vision import (
    Shot,
    average_colour,
    contact_sheet,
    local_metrics,
    render_prompts,
    render_report,
    vision_prompt,
)
from pipeline.writer import LLMError, complete_with_image, vision_configured

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures"


def solid(path: Path, colour: tuple[int, int, int], size=(320, 180)) -> Path:
    Image.new("RGB", size, colour).save(path)
    return path


class MetricsTests(unittest.TestCase):
    def test_brightness_ordering(self):
        with tempfile.TemporaryDirectory() as folder:
            light = local_metrics(solid(Path(folder) / "light.png", (245, 245, 245)))
            dark = local_metrics(solid(Path(folder) / "dark.png", (10, 10, 12)))
            self.assertGreater(light.brightness, dark.brightness)
            self.assertEqual(light.width, 320)

    def test_palette_reports_a_colour(self):
        with tempfile.TemporaryDirectory() as folder:
            metrics = local_metrics(solid(Path(folder) / "red.png", (200, 30, 30)))
            self.assertTrue(metrics.palette)
            self.assertTrue(metrics.top_colour.startswith("#"))

    def test_sample_thumbnail_reads(self):
        metrics = local_metrics(FIXTURES / "thumbs" / "v1.jpg")
        self.assertEqual((metrics.width, metrics.height), (1280, 720))


class SheetTests(unittest.TestCase):
    def test_grid_size_and_badges(self):
        with tempfile.TemporaryDirectory() as folder:
            images = [
                solid(Path(folder) / f"{index}.png", (30 * index, 40, 60)) for index in range(1, 5)
            ]
            sheet = contact_sheet(images, Path(folder) / "sheet.jpg", ["1", "2", "3", "4"], columns=2)
            with Image.open(sheet) as opened:
                self.assertEqual(opened.size, (2 * 480 + 3 * 14, 2 * 270 + 3 * 14))

    def test_empty_sheet_rejected(self):
        with self.assertRaises(ValueError):
            contact_sheet([], "/tmp/none.jpg")


class ReportTests(unittest.TestCase):
    def setUp(self):
        path = FIXTURES / "thumbs" / "v1.jpg"
        self.shot = Shot(label="Why Your City Is Always Out of Water", path=path, metrics=local_metrics(path))

    def test_report_lists_every_image(self):
        report = render_report([self.shot], channel_title="The Quiet Explainer")
        self.assertIn("Why Your City Is Always Out of Water", report)
        self.assertIn("Base tone", report)
        self.assertIn("vision-prompts.md", report)

    def test_model_read_is_embedded(self):
        self.shot.read = "TEXT: none\nFACE: none"
        report = render_report([self.shot], model_used=True)
        self.assertIn("FACE: none", report)
        self.assertNotIn("No vision model configured", report)

    def test_average_colour(self):
        self.assertRegex(average_colour([self.shot]), r"^#[0-9A-F]{6}$")

    def test_prompts_file_lists_images(self):
        prompts = render_prompts([self.shot])
        self.assertIn("v1.jpg", prompts)
        self.assertIn("TEXT: every word visible", prompts)

    def test_frame_prompt_differs(self):
        self.assertNotEqual(vision_prompt("frame"), vision_prompt("thumbnail"))


class ModelGuardTests(unittest.TestCase):
    def test_image_call_requires_config(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertFalse(vision_configured())
            with self.assertRaises(LLMError):
                complete_with_image("look", FIXTURES / "thumbs" / "v1.jpg")


if __name__ == "__main__":
    unittest.main()
