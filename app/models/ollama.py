import json
import urllib.error
import urllib.request

from app.models.base import ModelError, ModelProvider


class OllamaProvider(ModelProvider):
    def __init__(self, model: str, host: str, timeout: int = 300):
        self.model = model
        self.url = host.rstrip("/") + "/api/chat"
        self.host = host.rstrip("/")
        self.timeout = timeout

    def _read_json_lines(self, response):
        for line in response:
            chunk = json.loads(line)
            if "error" in chunk:
                raise ModelError(chunk["error"])
            yield chunk

    def _http_error(self, error: urllib.error.HTTPError) -> ModelError:
        if error.code == 404:
            return ModelError(f"Model not found. Run: ollama pull {self.model}")
        return ModelError(f"Ollama returned HTTP {error.code}.")

    def generate(self, messages):
        body = json.dumps({"model": self.model, "messages": messages, "stream": True})
        request = urllib.request.Request(
            self.url, data=body.encode(), headers={"Content-Type": "application/json"}
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                for line in response:
                    chunk = json.loads(line)
                    if "error" in chunk:
                        raise ModelError(chunk["error"])
                    yield chunk.get("message", {}).get("content", "")
                    if chunk.get("done"):
                        return
                raise ModelError("The reply was cut off before it finished.")
        except urllib.error.HTTPError as e:
            raise self._http_error(e) from e
        except urllib.error.URLError as e:
            raise ModelError("Can't reach Ollama. Is it running?") from e
        except TimeoutError as e:
            raise ModelError("The model took too long to reply.") from e
        except (OSError, ValueError) as e:
            raise ModelError("The connection to Ollama failed.") from e

    def list_models(self) -> list[str]:
        request = urllib.request.Request(self.host + "/api/tags")
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                data = json.loads(response.read())
        except urllib.error.HTTPError as e:
            raise self._http_error(e) from e
        except urllib.error.URLError as e:
            raise ModelError("Can't reach Ollama. Is it running?") from e
        except TimeoutError as e:
            raise ModelError("The model list took too long to load.") from e
        except (OSError, ValueError) as e:
            raise ModelError("The Ollama model list could not be read.") from e
        models = data.get("models", [])
        return [entry["name"] for entry in models if isinstance(entry, dict) and entry.get("name")]

    def pull_model(self, model: str):
        body = json.dumps({"model": model, "stream": True})
        request = urllib.request.Request(
            self.host + "/api/pull",
            data=body.encode(),
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                for chunk in self._read_json_lines(response):
                    status = chunk.get("status", "")
                    completed = chunk.get("completed")
                    total = chunk.get("total")
                    if status and completed is not None and total:
                        yield f"{status} ({completed * 100 // total}%)"
                    elif status:
                        yield status
        except urllib.error.HTTPError as e:
            raise self._http_error(e) from e
        except urllib.error.URLError as e:
            raise ModelError("Can't reach Ollama. Is it running?") from e
        except TimeoutError as e:
            raise ModelError("The model pull took too long.") from e
        except (OSError, ValueError) as e:
            raise ModelError("The model pull failed.") from e
