import niquests

from ollama_claude.config import Settings
from ollama_claude.domain.models import GenerationRequest
from ollama_claude.domain.models import GenerationResult


class OllamaClient:
    def __init__(self, settings: Settings) -> None:
        self._host = settings.host.rstrip("/")
        self._default_model = settings.default_model

    async def generate(self, request: GenerationRequest) -> GenerationResult:
        model = request.model or self._default_model
        async with niquests.AsyncSession() as session:
            resp = await session.post(
                f"{self._host}/api/generate",
                json={"model": model, "prompt": request.prompt, "stream": False},
                timeout=300.0,
            )
            resp.raise_for_status()
            return GenerationResult(text=resp.json()["response"], model=model)
