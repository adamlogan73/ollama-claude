from pathlib import Path

import pytest

from ollama_claude.config import Settings
from ollama_claude.infrastructure.file_reader import FileReader


@pytest.fixture
def reader() -> FileReader:
    return FileReader(settings=Settings())


def test_reads_existing_file(tmp_path: Path, reader: FileReader) -> None:
    f = tmp_path / "hello.py"
    f.write_text("print('hello')")
    result = reader.read(str(f))
    assert result.text == "print('hello')"
    assert result.path == str(f)


def test_raises_for_missing_file(reader: FileReader) -> None:
    with pytest.raises(FileNotFoundError):
        reader.read("/nonexistent/path/file.py")


def test_raises_for_directory(tmp_path: Path, reader: FileReader) -> None:
    with pytest.raises(FileNotFoundError):
        reader.read(str(tmp_path))


def test_raises_when_file_too_large(tmp_path: Path) -> None:
    settings = Settings(max_file_bytes=10)
    reader = FileReader(settings=settings)
    f = tmp_path / "big.py"
    f.write_text("x" * 11)
    with pytest.raises(ValueError, match="too large"):
        reader.read(str(f))


def test_read_many_returns_tuple(tmp_path: Path, reader: FileReader) -> None:
    files = [tmp_path / f"f{i}.py" for i in range(3)]
    for i, f in enumerate(files):
        f.write_text(f"x = {i}")
    result = reader.read_many([str(f) for f in files])
    assert len(result) == 3
    assert all(fc.text == f"x = {i}" for i, fc in enumerate(result))


def test_read_many_stops_on_first_error(
    tmp_path: Path,
    reader: FileReader,
) -> None:
    good = tmp_path / "good.py"
    good.write_text("x = 1")
    with pytest.raises(FileNotFoundError):
        reader.read_many([str(good), "/missing.py"])
