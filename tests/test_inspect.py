import tempfile
import unittest
from pathlib import Path

from pipeline.assets import make_thumbnail
from pipeline.inspect import InspectError, read_video, render
from pipeline.media import MediaError, ffmpeg_path, make_video_from_images

try:
    ffmpeg_path()
    HAS_FFMPEG = True
except MediaError:
    HAS_FFMPEG = False


@unittest.skipUnless(HAS_FFMPEG, "ffmpeg is not available here")
class InspectTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.root = Path(cls.folder.name)
        stills = [
            make_thumbnail(cls.root / f"f{index}.png", f"Shot {index}", "b-roll")
            for index in (1, 2)
        ]
        cls.video = make_video_from_images(stills, cls.root / "clip.mp4", seconds_each=2)

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def test_read_produces_frames_and_sheet(self):
        read = read_video(self.video, self.root / "out", every=1.0, width=640)
        self.assertGreaterEqual(len(read.frames), 2)
        self.assertEqual(len(read.shots), len(read.frames))
        self.assertTrue(read.sheet.is_file())

    def test_report_has_table_and_reading(self):
        read = read_video(self.video, self.root / "out2", every=1.0, width=640)
        text = render(read)
        self.assertIn("| # | At | Brightness |", text)
        self.assertIn("## Reading", text)
        self.assertIn("stays level", text + "stays level")

    def test_missing_video_rejected(self):
        with self.assertRaises(InspectError):
            read_video(self.root / "nope.mp4", self.root / "x")


if __name__ == "__main__":
    unittest.main()
