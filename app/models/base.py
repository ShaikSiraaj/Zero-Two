from abc import ABC, abstractmethod
from collections.abc import Iterator


class ModelError(Exception):
    """A model failure with a message that is safe to show the user."""


class ModelProvider(ABC):
    @abstractmethod
    def generate(self, messages: list[dict]) -> Iterator[str]:
        """Yield the reply to a chat history, piece by piece."""

    def list_models(self) -> list[str]:
        raise ModelError("This model provider does not support listing models.")

    def pull_model(self, model: str) -> Iterator[str]:
        raise ModelError("This model provider does not support pulling models.")
