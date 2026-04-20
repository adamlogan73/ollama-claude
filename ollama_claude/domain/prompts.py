from dataclasses import dataclass

from .models import FileContent
from .models import PromptOrdering


@dataclass(frozen=True)
class GenerateCodePrompt:
    prompt: str
    language: str = "Python"

    def build(self) -> str:
        return (
            f"Generate {self.language} code for the following:\n\n"
            f"{self.prompt}\n\n"
            f"Output complete, working code only."
        )


@dataclass(frozen=True)
class ExplainCodePrompt:
    code: str
    context: str = ""

    def build(self) -> str:
        ctx = f"\nContext: {self.context}" if self.context else ""
        return (
            f"Explain the following code clearly.{ctx}\n\n"
            f"```\n{self.code}\n```\n\n"
            f"Cover: purpose, key logic, and any notable patterns or concerns."
        )


@dataclass(frozen=True)
class ReviewCodePrompt:
    code: str
    focus: str = ""

    def build(self) -> str:
        focus_clause = f" Focus on: {self.focus}." if self.focus else ""
        return (
            f"Review the following code.{focus_clause}\n\n"
            f"```\n{self.code}\n```\n\n"
            f"Provide specific, actionable findings ordered by severity."
        )


@dataclass(frozen=True)
class RefactorCodePrompt:
    code: str
    goal: str = "improve clarity and maintainability"

    def build(self) -> str:
        return (
            f"Refactor the following code. Goal: {self.goal}\n\n"
            f"```\n{self.code}\n```\n\n"
            f"Output the refactored code followed by a brief explanation of changes."
        )


@dataclass(frozen=True)
class FixCodePrompt:
    code: str
    error: str = ""

    def build(self) -> str:
        error_clause = f"Error/Issue: {self.error}\n\n" if self.error else ""
        return (
            f"Fix the following code.\n\n"
            f"{error_clause}"
            f"```\n{self.code}\n```\n\n"
            "Output the fixed code followed by a brief explanation of what was"
            " changed."
        )


@dataclass(frozen=True)
class WriteTestsPrompt:
    code: str
    framework: str = ""

    def build(self) -> str:
        fw = f"{self.framework} " if self.framework else ""
        return (
            f"Write {fw}tests for the following code:\n\n"
            f"```\n{self.code}\n```\n\n"
            f"Output complete, runnable test code."
        )


@dataclass(frozen=True)
class GeneralTaskPrompt:
    task: str
    context: str = ""

    def build(self) -> str:
        ctx = f"\n\nContext:\n{self.context}" if self.context else ""
        return f"{self.task}{ctx}"


@dataclass(frozen=True)
class ReviewFilePrompt:
    file: FileContent
    focus: str = ""

    def build(self) -> str:
        focus_clause = (
            f"Focus on: {self.focus}."
            if self.focus
            else "Identify bugs, code smells, security issues, and improvement"
            " opportunities."
        )
        return (
            f"You are an expert code reviewer.\n\n"
            f"{focus_clause}\n\n"
            f"{self.file.as_block()}\n\n"
            f"Provide specific, actionable findings ordered by severity."
        )


@dataclass(frozen=True)
class ExplainFilePrompt:
    file: FileContent
    context: str = ""

    def build(self) -> str:
        ctx_clause = f"Additional context: {self.context}\n\n" if self.context else ""
        return (
            f"You are a code expert. Explain the following file clearly.\n\n"
            f"{ctx_clause}"
            f"{self.file.as_block()}\n\n"
            f"Cover: purpose, key components, and how they interact."
        )


@dataclass(frozen=True)
class AnalyzeFilesPrompt:
    files: tuple[FileContent, ...]
    task: str

    def build(self) -> str:
        blocks = "\n\n".join(f.as_block() for f in self.files)
        return (
            f"You are analyzing a codebase. Task: {self.task}\n\n"
            f"{blocks}\n\n"
            f"Provide a thorough analysis that directly addresses the task above."
        )


@dataclass(frozen=True)
class GenerateWithContextPrompt:
    prompt: str
    language: str
    context_files: tuple[FileContent, ...]
    ordering: PromptOrdering = PromptOrdering.CONTEXT_FIRST

    def build(self) -> str:
        intro = f"You are an expert {self.language} developer."
        task = f"Task: {self.prompt}"
        output_instruction = (
            f"Generate complete, working {self.language} code. "
            f"Output code only unless explanation is requested."
        )

        if not self.context_files:
            return f"{intro}\n\n{task}\n\n{output_instruction}"

        blocks = "\n\n".join(f.as_block() for f in self.context_files)

        if self.ordering == PromptOrdering.CONTEXT_FIRST:
            return (
                f"{intro}\n\n"
                "Study the following files to understand the codebase"
                " conventions and style:\n\n"
                f"{blocks}\n\n"
                f"{task}\n\n"
                f"{output_instruction} Match the style of the files above."
            )
        return (
            f"{intro}\n\n"
            f"{task}\n\n"
            "Use the following files as reference, extracting only what"
            " is relevant:\n\n"
            f"{blocks}\n\n"
            f"{output_instruction}"
        )
