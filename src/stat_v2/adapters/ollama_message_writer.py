import os
import httpx
from stat_v2.ports.message_writer import MessageWriter, ModelUnavailable

class OllamaMessageWriter(MessageWriter):
    def __init__(self) -> None:
        self.url = os.getenv("OLLAMA_URL", "http://localhost:11434/api/chat")
        self.model = os.environ["OLLAMA_MODEL"]
        self.num_ctx = int(os.getenv("OLLAMA_CTX_SIZE", "8192"))

    def write(self, system: str, user: str) -> str:
        try:
            response = httpx.post(self.url, timeout=60, json={
                "model": self.model,
                "messages": [{"role": "system", "content": system},
                             {"role": "user", "content": user}],
                "stream": False,
                "options": {"temperature": 0.7, "num_ctx": self.num_ctx},
            })
            response.raise_for_status()
        except httpx.HTTPError as exc:
            raise ModelUnavailable(f"Could not get a response from the model: {exc}") from exc
        return response.json()["message"]["content"].strip()