import unittest

from app.brain.brain import Brain
from app.models.base import ModelError, ModelProvider


class FakeProvider(ModelProvider):
    def __init__(self, fail=False):
        self.fail = fail

    def generate(self, messages):
        if self.fail:
            raise ModelError("boom")
        yield "Hel"
        yield "lo"


class BrainTests(unittest.TestCase):
    def test_reply_is_saved(self):
        brain = Brain(FakeProvider(), "sys")
        self.assertEqual("".join(brain.ask("hi")), "Hello")
        self.assertEqual(brain.history[-1]["content"], "Hello")

    def test_failure_is_not_saved(self):
        brain = Brain(FakeProvider(fail=True), "sys")
        with self.assertRaises(ModelError):
            list(brain.ask("hi"))
        self.assertEqual(brain.history, [])

    def test_history_is_trimmed(self):
        brain = Brain(FakeProvider(), "sys", max_history=2)
        list(brain.ask("one"))
        list(brain.ask("two"))
        self.assertEqual(len(brain.history), 2)
        self.assertEqual(brain.history[0]["content"], "two")


if __name__ == "__main__":
    unittest.main()
