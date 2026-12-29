import json
import tempfile
import unittest
from pathlib import Path

from app.brain.brain import Brain
from app.models.base import ModelProvider


class FakeProvider(ModelProvider):
    def generate(self, messages):
        yield "saved"


class PersistenceTests(unittest.TestCase):
    def test_history_is_loaded_and_saved(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "history.json"
            path.write_text(
                json.dumps([{"role": "user", "content": "old"}]), encoding="utf-8"
            )
            brain = Brain(FakeProvider(), "sys", history_file=str(path))
            self.assertEqual(brain.history[-1]["content"], "old")
            list(brain.ask("new"))
            loaded = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(loaded[-1]["content"], "saved")

    def test_corrupt_history_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "history.json"
            path.write_text("{bad json", encoding="utf-8")
            with self.assertRaises(ValueError):
                Brain(FakeProvider(), "sys", history_file=str(path))


if __name__ == "__main__":
    unittest.main()
