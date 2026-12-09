import unittest

from pipeline.ingest import (
    IngestError,
    IngestResult,
    check_rights,
    check_url,
    classify,
    render_result,
)


class UrlTests(unittest.TestCase):
    def test_single_video_is_allowed(self):
        for url in (
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            "https://youtu.be/dQw4w9WgXcQ",
            "https://www.youtube.com/shorts/dQw4w9WgXcQ",
        ):
            self.assertEqual(classify(url), "video")
            check_url(url)

    def test_channel_and_playlist_are_refused(self):
        for url in (
            "https://www.youtube.com/@someone",
            "https://www.youtube.com/channel/UCabc",
            "https://www.youtube.com/c/legacyname",
            "https://www.youtube.com/playlist?list=PL123",
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ&list=PL123",
        ):
            self.assertIn(classify(url), ("channel", "playlist"))
            with self.assertRaises(IngestError):
                check_url(url)


class RightsTests(unittest.TestCase):
    def test_known_rights_pass(self):
        for right in ("own", "licensed", "creative-commons", "public-domain", "permission"):
            self.assertEqual(check_rights(right), right)

    def test_case_and_spacing_normalised(self):
        self.assertEqual(check_rights("  OWN "), "own")

    def test_unknown_right_refused_with_options(self):
        with self.assertRaises(IngestError) as caught:
            check_rights("because I want it")
        self.assertIn("own", str(caught.exception))


class RenderTests(unittest.TestCase):
    def test_result_summary_lists_warnings(self):
        result = IngestResult(
            url="https://youtu.be/x",
            video=None,
            subtitle=None,
            thumbnail=None,
            info={"title": "A video"},
            rights={"right": "own", "reported_license": "Creative Commons Attribution"},
            warnings=["no note recorded for a licensed or permission-based download"],
        )
        text = render_result(result)
        self.assertIn("A video", text)
        self.assertIn("own", text)
        self.assertIn("Warnings", text)
        self.assertIn("inspect --video", text)


if __name__ == "__main__":
    unittest.main()
