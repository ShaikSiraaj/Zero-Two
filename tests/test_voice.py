import unittest

from app.voice.base import SpeechToTextProvider, TextToSpeechProvider
from app.voice.pipeline import VoicePipeline


class FakeSTT(SpeechToTextProvider):
    def listen(self):
        return "hello"


class FakeTTS(TextToSpeechProvider):
    def __init__(self):
        self.spoken = []

    def speak(self, text):
        self.spoken.append(text)


class VoicePipelineTests(unittest.TestCase):
    def test_pipeline_listens_and_speaks(self):
        tts = FakeTTS()
        pipeline = VoicePipeline(FakeSTT(), tts)
        self.assertEqual(pipeline.listen(), "hello")
        pipeline.speak("world")
        self.assertEqual(tts.spoken, ["world"])


if __name__ == "__main__":
    unittest.main()
