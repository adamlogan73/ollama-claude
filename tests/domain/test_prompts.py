from ollama_claude.domain.models import FileContent
from ollama_claude.domain.models import PromptOrdering
from ollama_claude.domain.prompts import AnalyzeFilesPrompt
from ollama_claude.domain.prompts import ExplainCodePrompt
from ollama_claude.domain.prompts import ExplainFilePrompt
from ollama_claude.domain.prompts import FixCodePrompt
from ollama_claude.domain.prompts import GeneralTaskPrompt
from ollama_claude.domain.prompts import GenerateCodePrompt
from ollama_claude.domain.prompts import GenerateWithContextPrompt
from ollama_claude.domain.prompts import RefactorCodePrompt
from ollama_claude.domain.prompts import ReviewCodePrompt
from ollama_claude.domain.prompts import ReviewFilePrompt
from ollama_claude.domain.prompts import WriteTestsPrompt

CODE = "def add(a, b):\n    return a + b"
FILE = FileContent(path="/src/utils.py", text=CODE)


class TestGenerateCodePrompt:
    def test_includes_language_and_prompt(self) -> None:
        result = GenerateCodePrompt(prompt="sort a list", language="Python").build()
        assert "Python" in result
        assert "sort a list" in result

    def test_default_language_is_python(self) -> None:
        result = GenerateCodePrompt(prompt="x").build()
        assert "Python" in result


class TestExplainCodePrompt:
    def test_includes_code(self) -> None:
        result = ExplainCodePrompt(code=CODE).build()
        assert CODE in result

    def test_context_included_when_provided(self) -> None:
        result = ExplainCodePrompt(code=CODE, context="used in tests").build()
        assert "used in tests" in result

    def test_no_context_clause_when_empty(self) -> None:
        result = ExplainCodePrompt(code=CODE, context="").build()
        assert "Context:" not in result


class TestReviewCodePrompt:
    def test_includes_code(self) -> None:
        assert CODE in ReviewCodePrompt(code=CODE).build()

    def test_focus_included_when_provided(self) -> None:
        result = ReviewCodePrompt(code=CODE, focus="performance").build()
        assert "performance" in result

    def test_no_focus_clause_when_empty(self) -> None:
        result = ReviewCodePrompt(code=CODE).build()
        assert "Focus on" not in result


class TestRefactorCodePrompt:
    def test_includes_code_and_goal(self) -> None:
        result = RefactorCodePrompt(code=CODE, goal="reduce nesting").build()
        assert CODE in result
        assert "reduce nesting" in result


class TestFixCodePrompt:
    def test_includes_code(self) -> None:
        assert CODE in FixCodePrompt(code=CODE).build()

    def test_error_included_when_provided(self) -> None:
        result = FixCodePrompt(code=CODE, error="TypeError on line 2").build()
        assert "TypeError on line 2" in result

    def test_no_error_clause_when_empty(self) -> None:
        result = FixCodePrompt(code=CODE).build()
        assert "Error/Issue:" not in result


class TestWriteTestsPrompt:
    def test_includes_code(self) -> None:
        assert CODE in WriteTestsPrompt(code=CODE).build()

    def test_framework_included_when_provided(self) -> None:
        result = WriteTestsPrompt(code=CODE, framework="pytest").build()
        assert "pytest" in result

    def test_no_framework_prefix_when_empty(self) -> None:
        result = WriteTestsPrompt(code=CODE).build()
        assert "Write tests" in result


class TestGeneralTaskPrompt:
    def test_task_in_output(self) -> None:
        assert "summarise" in GeneralTaskPrompt(task="summarise this").build()

    def test_context_appended_when_provided(self) -> None:
        result = GeneralTaskPrompt(task="do x", context="extra info").build()
        assert "extra info" in result


class TestReviewFilePrompt:
    def test_includes_file_block(self) -> None:
        result = ReviewFilePrompt(file=FILE).build()
        assert FILE.as_block() in result

    def test_focus_clause_when_provided(self) -> None:
        result = ReviewFilePrompt(file=FILE, focus="security").build()
        assert "security" in result

    def test_default_focus_when_empty(self) -> None:
        result = ReviewFilePrompt(file=FILE).build()
        assert "Identify" in result


class TestExplainFilePrompt:
    def test_includes_file_block(self) -> None:
        assert FILE.as_block() in ExplainFilePrompt(file=FILE).build()

    def test_context_included_when_provided(self) -> None:
        result = ExplainFilePrompt(file=FILE, context="called by main").build()
        assert "called by main" in result


class TestAnalyzeFilesPrompt:
    def test_all_file_blocks_present(self) -> None:
        f2 = FileContent(path="/src/other.py", text="y = 2")
        result = AnalyzeFilesPrompt(files=(FILE, f2), task="find deps").build()
        assert FILE.as_block() in result
        assert f2.as_block() in result
        assert "find deps" in result


class TestGenerateWithContextPrompt:
    def test_no_context_files(self) -> None:
        result = GenerateWithContextPrompt(
            prompt="parse JSON",
            language="Python",
            context_files=(),
        ).build()
        assert "parse JSON" in result
        assert "Python" in result

    def test_context_first_puts_files_before_task(self) -> None:
        result = GenerateWithContextPrompt(
            prompt="add logging",
            language="Python",
            context_files=(FILE,),
            ordering=PromptOrdering.CONTEXT_FIRST,
        ).build()
        assert result.index(FILE.as_block()) < result.index("add logging")

    def test_task_first_puts_task_before_files(self) -> None:
        result = GenerateWithContextPrompt(
            prompt="add logging",
            language="Python",
            context_files=(FILE,),
            ordering=PromptOrdering.TASK_FIRST,
        ).build()
        assert result.index("add logging") < result.index(FILE.as_block())

    def test_default_ordering_is_context_first(self) -> None:
        p = GenerateWithContextPrompt(
            prompt="x",
            language="Python",
            context_files=(FILE,),
        )
        assert p.ordering == PromptOrdering.CONTEXT_FIRST
