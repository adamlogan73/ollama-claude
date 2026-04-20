from dataclasses import FrozenInstanceError

import pytest

from ollama_claude.domain.models import FileContent


def test_file_block_format() -> None:
    fc = FileContent(path="/src/foo.py", text="x = 1")
    block = fc.as_block()
    assert block.startswith("━━━ FILE: /src/foo.py ━━━")
    assert "x = 1" in block
    assert block.endswith("━━━ END: /src/foo.py ━━━")


def test_file_block_preserves_multiline_content() -> None:
    text = "def foo():\n    return 1\n"
    fc = FileContent(path="foo.py", text=text)
    assert text in fc.as_block()


def test_file_content_is_immutable() -> None:
    fc = FileContent(path="a.py", text="x")
    with pytest.raises(FrozenInstanceError):
        fc.path = "b.py"  # type: ignore[misc]
