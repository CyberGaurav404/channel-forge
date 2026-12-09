import shutil
import tempfile
import unittest
from pathlib import Path

from pipeline.assets import make_thumbnail
from pipeline.media import MediaError, extract_frames, ffmpeg_path, length, make_video_from_images

try:
    FFMPEG = ffmpeg_path()
except MediaError:
    FFMPEG = None


@unittest.skipUnless(FFMPEG, "ffmpeg is not available here")
class MediaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.root = Path(cls.folder.name)
        stills = [
            make_thumbnail(cls.root / f"s{index}.png", f"Shot {index}", "b-roll")
            for index in (1, 2, 3)
        ]
        cls.video = make_video_from_images(stills, cls.root / "clip.mp4", seconds_each=2)

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def test_ffmpeg_found(self):
        self.assertTrue(Path(FFMPEG).exists() or shutil.which("ffmpeg"))

    def test_video_is_made_and_measurable(self):
        self.assertTrue(self.video.is_file())
        seconds = length(self.video)
        self.assertIsNotNone(seconds)
        self.assertGreater(seconds, 3)

    def test_frames_extracted(self):
        frames = extract_frames(self.video, self.root / "frames", every=1.0, width=640)
        self.assertGreaterEqual(len(frames), 3)
        self.assertTrue(frames[0].name.startswith("frame-"))

    def test_missing_video_rejected(self):
        with self.assertRaises(MediaError):
            extract_frames(self.root / "nope.mp4", self.root / "x")


if __name__ == "__main__":
    unittest.main()
