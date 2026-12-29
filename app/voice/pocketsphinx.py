from app.voice.base import SpeechToTextProvider, VoiceError


class PocketSphinxProvider(SpeechToTextProvider):
    def __init__(
        self,
        microphone_index: int | None = None,
        timeout: int = 5,
        phrase_time_limit: float = 10,
    ):
        self.microphone_index = microphone_index
        self.timeout = timeout
        self.phrase_time_limit = phrase_time_limit

    def listen(self) -> str:
        try:
            import speech_recognition as sr
        except ImportError as e:
            raise VoiceError(
                "Voice dependencies are missing. Run: pip install -r requirements-voice.txt"
            ) from e
        try:
            recognizer = sr.Recognizer()
            with sr.Microphone(device_index=self.microphone_index) as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = recognizer.listen(
                    source,
                    timeout=self.timeout,
                    phrase_time_limit=self.phrase_time_limit,
                )
            text = recognizer.recognize_sphinx(audio)
        except sr.WaitTimeoutError as e:
            raise VoiceError("No speech was detected.") from e
        except sr.UnknownValueError as e:
            raise VoiceError("Speech could not be understood.") from e
        except (OSError, AttributeError) as e:
            raise VoiceError("The microphone could not be opened.") from e
        except Exception as e:
            raise VoiceError("Local speech recognition failed.") from e
        return text.strip()
