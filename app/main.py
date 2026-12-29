import logging

from app.brain.brain import Brain
from app.core.config import load_config
from app.models.base import ModelError
from app.models.ollama import OllamaProvider

log = logging.getLogger("zero_two")


def main():
    try:
        config = load_config()
    except (ValueError, OSError) as e:
        print(f"Config error: {e}")
        return
    if config.provider != "ollama":
        print(f"Unknown provider: {config.provider}")
        return

    logging.basicConfig(
        filename=config.log_file,
        encoding="utf-8",
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )
    provider = OllamaProvider(config.model, config.host, config.timeout)
    try:
        brain = Brain(
            provider, config.system_prompt, config.max_history, config.history_file
        )
    except (ValueError, OSError) as e:
        print(f"History error: {e}")
        return
    print(
        f"Zero Two ({config.model}). Commands: /reset /models /pull /exit"
    )

    while True:
        try:
            text = input("\nYou > ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not text:
            continue
        if text == "/exit":
            break
        if text == "/reset":
            try:
                brain.reset()
                print("Conversation cleared.")
            except OSError as e:
                print(f"[error] Could not clear saved history: {e}")
                log.error("History reset failed: %s", e)
            continue
        if text == "/models":
            try:
                models = provider.list_models()
                print("\n".join(models) if models else "No models found.")
            except ModelError as e:
                print(f"[error] {e}")
                log.error("Model list error: %s", e)
            continue
        if text.startswith("/pull"):
            model = text.split(maxsplit=1)[1] if len(text.split(maxsplit=1)) > 1 else config.model
            try:
                for status in provider.pull_model(model):
                    print(status)
                print(f"Pull complete: {model}")
            except ModelError as e:
                print(f"[error] {e}")
                log.error("Model pull error: %s", e)
            continue

        print("Zero Two > ", end="", flush=True)
        try:
            for piece in brain.ask(text):
                print(piece, end="", flush=True)
            print()
            log.info("Reply completed")
        except ModelError as e:
            print(f"\n[error] {e}")
            log.error("Model error: %s", e)
        except KeyboardInterrupt:
            print("\n[stopped]")
        except OSError as e:
            print(f"\n[error] Could not save conversation history: {e}")
            log.error("History save failed: %s", e)

    print("\nGoodbye.")


if __name__ == "__main__":
    main()
