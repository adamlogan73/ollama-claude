from mcp.server.fastmcp import FastMCP

from .config import Settings
from .domain.models import GenerationRequest
from .domain.models import Prompt
from .domain.models import PromptOrdering
from .domain.prompts import AnalyzeFilesPrompt
from .domain.prompts import ExplainCodePrompt
from .domain.prompts import ExplainFilePrompt
from .domain.prompts import FixCodePrompt
from .domain.prompts import GeneralTaskPrompt
from .domain.prompts import GenerateCodePrompt
from .domain.prompts import GenerateWithContextPrompt
from .domain.prompts import RefactorCodePrompt
from .domain.prompts import ReviewCodePrompt
from .domain.prompts import ReviewFilePrompt
from .domain.prompts import WriteTestsPrompt
from .infrastructure.file_reader import FileReader
from .infrastructure.ollama_client import OllamaClient

mcp = FastMCP("ollama-claude")

_settings = Settings()
_client = OllamaClient(settings=_settings)
_reader = FileReader(settings=_settings)


async def _generate(prompt_obj: Prompt, model: str) -> str:
    result = await _client.generate(
        GenerationRequest(prompt=prompt_obj.build(), model=model),
    )
    return result.text


@mcp.tool()
async def ollama_generate_code(
    prompt: str,
    language: str = "Python",
    model: str = "",
) -> str:
    """Generate code in the specified language."""
    return await _generate(
        GenerateCodePrompt(prompt=prompt, language=language),
        model=model,
    )


@mcp.tool()
async def ollama_explain_code(code: str, context: str = "", model: str = "") -> str:
    """Explain what a piece of code does."""
    return await _generate(ExplainCodePrompt(code=code, context=context), model=model)


@mcp.tool()
async def ollama_review_code(code: str, focus: str = "", model: str = "") -> str:
    """Review code for issues, bugs, or quality problems."""
    return await _generate(ReviewCodePrompt(code=code, focus=focus), model=model)


@mcp.tool()
async def ollama_refactor_code(
    code: str,
    goal: str = "improve clarity and maintainability",
    model: str = "",
) -> str:
    """Refactor code toward a specific goal."""
    return await _generate(RefactorCodePrompt(code=code, goal=goal), model=model)


@mcp.tool()
async def ollama_fix_code(code: str, error: str = "", model: str = "") -> str:
    """Fix a bug or error in code."""
    return await _generate(FixCodePrompt(code=code, error=error), model=model)


@mcp.tool()
async def ollama_write_tests(
    code: str,
    framework: str = "",
    model: str = "",
) -> str:
    """Write tests for a piece of code."""
    return await _generate(
        WriteTestsPrompt(code=code, framework=framework),
        model=model,
    )


@mcp.tool()
async def ollama_general_task(task: str, context: str = "", model: str = "") -> str:
    """Perform a general coding task or question."""
    return await _generate(GeneralTaskPrompt(task=task, context=context), model=model)


@mcp.tool()
async def ollama_review_file(
    file_path: str,
    focus: str = "",
    model: str = "",
) -> str:
    """Read a file and review it. File content never enters Claude's context."""
    file = _reader.read(file_path)
    return await _generate(ReviewFilePrompt(file=file, focus=focus), model=model)


@mcp.tool()
async def ollama_explain_file(
    file_path: str,
    context: str = "",
    model: str = "",
) -> str:
    """Read a file and explain it. File content never enters Claude's context."""
    file = _reader.read(file_path)
    return await _generate(ExplainFilePrompt(file=file, context=context), model=model)


@mcp.tool()
async def ollama_analyze_files(
    file_paths: list[str],
    task: str,
    model: str = "",
) -> str:
    """Read multiple files and analyze them for a task. Contents never enter Claude's
    context."""
    files = _reader.read_many(file_paths)
    return await _generate(AnalyzeFilesPrompt(files=files, task=task), model=model)


@mcp.tool()
async def ollama_generate_code_with_context(
    prompt: str,
    language: str = "Python",
    context_files: list[str] | None = None,
    ordering: str = PromptOrdering.CONTEXT_FIRST,
    model: str = "",
) -> str:
    """Generate code using context files as reference. Contents never enter Claude's
    context.

    ordering: 'context_first' primes style-matching; 'task_first' filters large
    contexts.
    """
    if context_files is None:
        context_files = []
    files = _reader.read_many(context_files)
    return await _generate(
        GenerateWithContextPrompt(
            prompt=prompt,
            language=language,
            context_files=files,
            ordering=PromptOrdering(ordering),
        ),
        model=model,
    )


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
