import tomllib
from dataclasses import dataclass, fields
from pathlib import Path
from urllib.parse import urlparse


@dataclass
class Config:
    provider: str = "ollama"
    model: str = "llama3.2:3b"
    host: str = "http://localhost:11434"
    timeout: int = 300
    system_prompt: str = "You are Zero Two, a helpful personal assistant. Be clear and concise."
    max_history: int = 20
    log_file: str = "zero_two.log"
    history_file: str = "zero_two_history.json"
    voice_enabled: bool = True
    speak_enabled: bool = False
    stt_provider: str = "pocketsphinx"
    tts_provider: str = "pyttsx3"
    microphone_index: int | None = None
    voice_timeout: int = 5
    phrase_time_limit: float = 10
    voice_rate: int = 180
    voice_volume: float = 1.0


def load_config(path: str = "config.toml") -> Config:
    file = Path(path)
    if not file.exists():
        return Config()
    data = tomllib.loads(file.read_text(encoding="utf-8-sig"))
    unknown = set(data) - {f.name for f in fields(Config)}
    if unknown:
        raise ValueError(f"Unknown settings in {path}: {', '.join(sorted(unknown))}")
    try:
        config = Config(**data)
    except TypeError as e:
        raise ValueError(f"Invalid settings in {path}: {e}") from e

    if config.provider != "ollama":
        raise ValueError(f"Unsupported provider in {path}: {config.provider}")
    for name in (
        "model",
        "host",
        "system_prompt",
        "log_file",
        "history_file",
        "stt_provider",
        "tts_provider",
    ):
        if not isinstance(getattr(config, name), str) or not getattr(config, name).strip():
            raise ValueError(f"{name} must be a non-empty string")
    if not isinstance(config.timeout, int) or isinstance(config.timeout, bool) or config.timeout <= 0:
        raise ValueError("timeout must be a positive integer")
    if (
        not isinstance(config.max_history, int)
        or isinstance(config.max_history, bool)
        or config.max_history < 0
    ):
        raise ValueError("max_history must be a non-negative integer")
    parsed_host = urlparse(config.host)
    if parsed_host.scheme not in {"http", "https"} or not parsed_host.netloc:
        raise ValueError("host must be a valid HTTP or HTTPS URL")
    if not isinstance(config.voice_enabled, bool) or not isinstance(config.speak_enabled, bool):
        raise ValueError("voice_enabled and speak_enabled must be booleans")
    if config.stt_provider != "pocketsphinx":
        raise ValueError("Unsupported STT provider")
    if config.tts_provider != "pyttsx3":
        raise ValueError("Unsupported TTS provider")
    if (
        config.microphone_index is not None
        and (
            not isinstance(config.microphone_index, int)
            or isinstance(config.microphone_index, bool)
            or config.microphone_index < 0
        )
    ):
        raise ValueError("microphone_index must be a non-negative integer or null")
    if (
        not isinstance(config.voice_timeout, int)
        or isinstance(config.voice_timeout, bool)
        or config.voice_timeout <= 0
    ):
        raise ValueError("voice_timeout must be a positive integer")
    if (
        not isinstance(config.phrase_time_limit, (int, float))
        or isinstance(config.phrase_time_limit, bool)
        or config.phrase_time_limit <= 0
    ):
        raise ValueError("phrase_time_limit must be a positive number")
    if (
        not isinstance(config.voice_rate, int)
        or isinstance(config.voice_rate, bool)
        or config.voice_rate <= 0
    ):
        raise ValueError("voice_rate must be a positive integer")
    if (
        not isinstance(config.voice_volume, (int, float))
        or isinstance(config.voice_volume, bool)
        or not 0 <= config.voice_volume <= 1
    ):
        raise ValueError("voice_volume must be between 0 and 1")
    return config
