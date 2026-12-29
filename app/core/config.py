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
    for name in ("model", "host", "system_prompt", "log_file", "history_file"):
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
    return config
