from abc import ABC, abstractmethod


class VoiceError(Exception):
    """A voice failure with a message that is safe to show the user."""


class SpeechToTextProvider(ABC):
    @abstractmethod
    def listen(self) -> str:
        """Listen through a microphone and return recognized text."""


class TextToSpeechProvider(ABC):
    @abstractmethod
    def speak(self, text: str) -> None:
        """Speak text through the configured output device."""
