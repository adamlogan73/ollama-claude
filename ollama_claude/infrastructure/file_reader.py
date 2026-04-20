from pathlib import Path

from ollama_claude.config import Settings
from ollama_claude.domain.models import FileContent


class FileReader:
    def __init__(self, settings: Settings) -> None:
        self._max_bytes = settings.max_file_bytes

    def read(self, path: str) -> FileContent:
        p = Path(path).expanduser().resolve()
        if not p.is_file():
            msg = f"Not a file: {path}"
            raise FileNotFoundError(msg)
        size = p.stat().st_size
        if size > self._max_bytes:
            msg = f"File too large ({size:,} bytes > {self._max_bytes:,} limit): {path}"
            raise ValueError(
                msg,
            )
        return FileContent(
            path=str(p),
            text=p.read_text(encoding="utf-8", errors="replace"),
        )

    def read_many(self, paths: list[str]) -> tuple[FileContent, ...]:
        return tuple(self.read(path) for path in paths)
