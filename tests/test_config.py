import tempfile
import unittest
from pathlib import Path

from app.core.config import load_config


class ConfigTests(unittest.TestCase):
    def test_missing_config_returns_defaults(self):
        config = load_config("missing-config.toml")
        self.assertEqual(config.provider, "ollama")
        self.assertEqual(config.history_file, "zero_two_history.json")

    def test_invalid_timeout_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.toml"
            path.write_text('timeout = "300"', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "timeout"):
                load_config(str(path))

    def test_unknown_setting_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.toml"
            path.write_text("unknown = true", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Unknown settings"):
                load_config(str(path))

    def test_invalid_voice_volume_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.toml"
            path.write_text("voice_volume = 2.0", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "voice_volume"):
                load_config(str(path))


if __name__ == "__main__":
    unittest.main()
