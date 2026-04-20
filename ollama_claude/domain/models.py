from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol


class PromptOrdering(StrEnum):
    CONTEXT_FIRST = "context_first"
    TASK_FIRST = "task_first"


class Prompt(Protocol):
    def build(self) -> str: ...


@dataclass(frozen=True)
class FileContent:
    path: str
    text: str

    def as_block(self) -> str:
        return f"━━━ FILE: {self.path} ━━━\n{self.text}\n━━━ END: {self.path} ━━━"


@dataclass(frozen=True)
class GenerationRequest:
    prompt: str
    model: str


@dataclass(frozen=True)
class GenerationResult:
    text: str
    model: str
