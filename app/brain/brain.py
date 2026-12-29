import json
from pathlib import Path

from app.models.base import ModelProvider


class Brain:
    def __init__(
        self,
        provider: ModelProvider,
        system_prompt: str,
        max_history: int = 20,
        history_file: str | None = None,
    ):
        self.provider = provider
        self.system_prompt = system_prompt
        self.max_history = max_history
        self.history: list[dict] = []
        self.history_file = Path(history_file) if history_file else None
        if self.history_file and self.history_file.exists():
            data = json.loads(self.history_file.read_text(encoding="utf-8"))
            if not isinstance(data, list):
                raise ValueError("Conversation history must be a JSON list.")
            for item in data:
                if (
                    not isinstance(item, dict)
                    or item.get("role") not in {"user", "assistant"}
                    or not isinstance(item.get("content"), str)
                ):
                    raise ValueError("Conversation history contains an invalid message.")
            self.history = data
            self.history = self.history[-self.max_history:] if self.max_history > 0 else []

    def _save_history(self):
        if not self.history_file:
            return
        temp = self.history_file.with_suffix(self.history_file.suffix + ".tmp")
        temp.write_text(json.dumps(self.history, ensure_ascii=False, indent=2), encoding="utf-8")
        temp.replace(self.history_file)

    def ask(self, text: str):
        user = {"role": "user", "content": text}
        messages = [{"role": "system", "content": self.system_prompt}, *self.history, user]
        parts = []
        for piece in self.provider.generate(messages):
            parts.append(piece)
            yield piece
        # Saved only after a full reply, so failures don't pollute the history.
        self.history += [user, {"role": "assistant", "content": "".join(parts)}]
        self.history = self.history[-self.max_history:] if self.max_history > 0 else []
        self._save_history()

    def reset(self):
        self.history = []
        self._save_history()
