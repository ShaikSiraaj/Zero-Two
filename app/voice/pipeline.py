from app.voice.base import SpeechToTextProvider, TextToSpeechProvider


class VoicePipeline:
    def __init__(
        self,
        speech_to_text: SpeechToTextProvider,
        text_to_speech: TextToSpeechProvider,
    ):
        self.speech_to_text = speech_to_text
        self.text_to_speech = text_to_speech

    def listen(self) -> str:
        return self.speech_to_text.listen()

    def speak(self, text: str) -> None:
        self.text_to_speech.speak(text)
