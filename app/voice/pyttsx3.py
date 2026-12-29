from app.voice.base import TextToSpeechProvider, VoiceError


class Pyttsx3Provider(TextToSpeechProvider):
    def __init__(self, rate: int = 180, volume: float = 1.0):
        self.rate = rate
        self.volume = volume

    def speak(self, text: str) -> None:
        try:
            import pyttsx3
        except ImportError as e:
            raise VoiceError(
                "Voice dependencies are missing. Run: pip install -r requirements-voice.txt"
            ) from e
        try:
            engine = pyttsx3.init()
            engine.setProperty("rate", self.rate)
            engine.setProperty("volume", self.volume)
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            raise VoiceError("Text-to-speech failed.") from e
