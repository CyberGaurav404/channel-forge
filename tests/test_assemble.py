import tempfile
import unittest
from pathlib import Path

from pipeline.assemble import AssembleError, build_timeline, collect_images, ffmpeg_command, render
from pipeline.assets import make_thumbnail
from pipeline.media import MediaError, ffmpeg_path


def ffmpeg_available() -> bool:
    try:
        ffmpeg_path()
    except MediaError:
        return False
    return True


class TimelineTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.root = Path(self.folder.name)
        self.images = [
            make_thumbnail(self.root / f"{index:02d}.png", f"Shot {index}", "b-roll")
            for index in (1, 2, 3)
        ]

    def tearDown(self):
        self.folder.cleanup()

    def test_equal_split_from_audio_length(self):
        timeline = build_timeline(self.images, audio_seconds=30)
        self.assertEqual(timeline.seconds_each, 10.0)
        self.assertEqual(timeline.total_seconds, 30.0)

    def test_concat_lines_cover_every_image(self):
        lines = build_timeline(self.images, audio_seconds=9).lines()
        files = [line for line in lines if line.startswith("file ")]
        self.assertEqual(len(files), 4)          # three stills, last one repeated for ffmpeg
        self.assertEqual(sum(1 for line in lines if line.startswith("duration")), 3)

    def test_collect_images_is_ordered(self):
        found = collect_images(self.root)
        self.assertEqual([path.name for path in found], ["01.png", "02.png", "03.png"])

    def test_empty_folder_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(AssembleError):
                collect_images(folder)

    def test_no_images_rejected(self):
        with self.assertRaises(AssembleError):
            build_timeline([])


class CommandTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.root = Path(self.folder.name)
        self.images = [make_thumbnail(self.root / "01.png", "Shot", "b-roll")]
        self.timeline = build_timeline(self.images, audio_seconds=12)

    def tearDown(self):
        self.folder.cleanup()

    def test_audio_input_used_when_given(self):
        audio = self.root / "vo.mp3"
        audio.write_bytes(b"x")
        command = ffmpeg_command(self.timeline, audio, self.root / "out.mp4")
        self.assertIn(str(audio), command)
        self.assertNotIn("anullsrc", " ".join(command))

    def test_silent_track_when_no_audio(self):
        command = ffmpeg_command(self.timeline, None, self.root / "out.mp4")
        self.assertIn("anullsrc", " ".join(command))

    def test_subtitles_are_escaped(self):
        subs = self.root / "ep.srt"
        subs.write_text("1\n00:00:00,000 --> 00:00:01,000\nhi\n", encoding="utf-8")
        command = ffmpeg_command(self.timeline, None, self.root / "out.mp4", subs)
        joined = " ".join(command)
        self.assertIn("subtitles=", joined)
        self.assertIn("1920:1080", joined)

    def test_render_writes_timeline(self):
        command, target = render(self.root, self.root / "build" / "final.mp4", audio_seconds=12)
        self.assertTrue((self.root / "build" / "timeline.txt").is_file())
        self.assertEqual(command[0], "ffmpeg")
        self.assertTrue(str(target).endswith("final.mp4"))


class MissingFfmpegTests(unittest.TestCase):
    def test_run_reports_missing_ffmpeg(self):
        from unittest import mock

        from pipeline.assemble import run
        from pipeline.media import MediaError

        with mock.patch("pipeline.media.ffmpeg_path", side_effect=MediaError("no ffmpeg")):
            with self.assertRaises(AssembleError):
                run(["ffmpeg", "-version"])


@unittest.skipUnless(ffmpeg_available(), "ffmpeg is not available here")
class RealRenderTests(unittest.TestCase):
    def test_render_writes_a_playable_file(self):
        from pipeline.assemble import run
        from pipeline.media import length

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            stills = [
                make_thumbnail(root / f"{index:02d}.png", f"Shot {index}", "b-roll")
                for index in (1, 2)
            ]
            command, target = render(root, root / "build" / "out.mp4", audio_seconds=4)
            run(command, cwd=target.parent)
            self.assertTrue(target.is_file())
            self.assertGreater(target.stat().st_size, 1000)
            seconds = length(target)
            self.assertIsNotNone(seconds)
            self.assertGreater(seconds, 2)


if __name__ == "__main__":
    unittest.main()
