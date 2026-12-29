import io
import unittest
from unittest.mock import patch

from app.models.ollama import OllamaProvider


class OllamaProviderTests(unittest.TestCase):
    @patch("urllib.request.urlopen")
    def test_list_models(self, urlopen):
        urlopen.return_value = io.BytesIO(b'{"models":[{"name":"one"},{"name":"two"}]}')
        provider = OllamaProvider("model", "http://localhost:11434")
        self.assertEqual(provider.list_models(), ["one", "two"])

    @patch("urllib.request.urlopen")
    def test_pull_model_reports_status(self, urlopen):
        urlopen.return_value = io.BytesIO(
            b'{"status":"pulling","completed":50,"total":100}\n'
            b'{"status":"success"}\n'
        )
        provider = OllamaProvider("model", "http://localhost:11434")
        self.assertEqual(list(provider.pull_model("model")), ["pulling (50%)", "success"])


if __name__ == "__main__":
    unittest.main()
