import os
from pathlib import Path

import httpx

OLLAMA_HOST: str = os.getenv("OLLAMA_HOST", "http://localhost:11434")
DEFAULT_MODEL: str = os.getenv("OLLAMA_DEFAULT_MODEL", "qwen3-coder:30b")
MAX_FILE_BYTES: int = 1_000_000


class OllamaClient:
    def __init__(
        self,
        host: str = OLLAMA_HOST,
        default_model: str = DEFAULT_MODEL,
    ) -> None:
        self.host = host.rstrip("/")
        self.default_model = default_model

    async def generate(self, prompt: str, model: str = "") -> str:
        effective_model = model or self.default_model
        async with httpx.AsyncClient(timeout=300.0) as http:
            resp = await http.post(
                f"{self.host}/api/generate",
                json={"model": effective_model, "prompt": prompt, "stream": False},
            )
            resp.raise_for_status()
            return resp.json()["response"]

    def read_file(self, path: str) -> str:
        p = Path(path).expanduser().resolve()
        if not p.is_file():
            msg = f"Not a file: {path}"
            raise FileNotFoundError(msg)
        size = p.stat().st_size
        if size > MAX_FILE_BYTES:
            msg = f"File too large ({size:,} bytes > {MAX_FILE_BYTES:,} limit): {path}"
            raise ValueError(
                msg,
            )
        return p.read_text(encoding="utf-8", errors="replace")

    @staticmethod
    def file_block(path: str, content: str) -> str:
        return f"━━━ FILE: {path} ━━━\n{content}\n━━━ END: {path} ━━━"
