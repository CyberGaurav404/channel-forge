import json
import unittest

from pipeline.interview import MAX_QUESTIONS, build_questions, render_json, render_questions


class QuestionTests(unittest.TestCase):
    def test_all_unknown_asks_five_in_priority_order(self):
        questions = build_questions()
        self.assertEqual(len(questions), MAX_QUESTIONS)
        self.assertEqual([q.key for q in questions][:2], ["topic", "audience"])

    def test_known_answers_are_not_asked(self):
        questions = build_questions(topic="Water in cities", audience="city planners")
        keys = [q.key for q in questions]
        self.assertNotIn("topic", keys)
        self.assertNotIn("audience", keys)
        self.assertIn("minutes", keys)

    def test_everything_known_asks_nothing(self):
        questions = build_questions(
            topic="t", audience="a", minutes=8, language="en-IN",
            on_camera="voiceover only", footage="no", transcript="yes", cadence="1",
        )
        self.assertEqual(questions, [])

    def test_limit_respected(self):
        self.assertEqual(len(build_questions(limit=2)), 2)

    def test_topic_is_the_only_required_one(self):
        required = [q.key for q in build_questions() if q.required]
        self.assertEqual(required, ["topic"])

    def test_choices_are_offered_where_it_helps(self):
        by_key = {q.key: q for q in build_questions()}
        self.assertTrue(by_key["on_camera"].choices)
        self.assertTrue(by_key["footage"].choices)


class RenderTests(unittest.TestCase):
    def test_markdown_has_rules_and_reply_template(self):
        text = render_questions(build_questions(), link="https://youtu.be/x")
        self.assertIn("one batch", text)
        self.assertIn("Reply template", text)
        self.assertIn("topic: ", text)
        self.assertIn("Do not start the outline", text)

    def test_nothing_missing_message(self):
        text = render_questions([])
        self.assertIn("Nothing missing", text)

    def test_json_shape(self):
        payload = json.loads(render_json(build_questions(limit=2), link="https://youtu.be/x"))
        self.assertEqual(len(payload["questions"]), 2)
        self.assertEqual(payload["link"], "https://youtu.be/x")
        self.assertIn("rules", payload)


if __name__ == "__main__":
    unittest.main()
