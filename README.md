# ollama-claude

An MCP server that exposes [Ollama](https://ollama.com) as a coding tool provider for [Claude Code](https://claude.ai/code). Offload token-heavy work — file reviews, explanations, code generation — to a local model so only the output enters Claude's context window.

## Prerequisites

- [Ollama](https://ollama.com) running locally with at least one model pulled
- [uv](https://docs.astral.sh/uv/) installed
- [Claude Code](https://claude.ai/code) CLI

## Installation

```bash
uv tool install git+https://github.com/adamlogan73/ollama-claude
claude mcp add --scope user ollama-claude -- ollama-claude
```

Restart Claude Code — the tools will be available in any project.

## Configuration

| Env var | Default | Description |
|---|---|---|
| `OLLAMA_HOST` | `http://localhost:11434` | Ollama API base URL |
| `OLLAMA_DEFAULT_MODEL` | `qwen3-coder:30b` | Model used when `model` param is omitted |
| `OLLAMA_MAX_FILE_BYTES` | `1000000` | Max file size for file-aware tools (bytes) |

## Tools

### String-based

| Tool | Key params |
|---|---|
| `ollama_generate_code` | `prompt`, `language` |
| `ollama_explain_code` | `code`, `context` |
| `ollama_review_code` | `code`, `focus` |
| `ollama_refactor_code` | `code`, `goal` |
| `ollama_fix_code` | `code`, `error` |
| `ollama_write_tests` | `code`, `framework` |
| `ollama_general_task` | `task`, `context` |

### File-aware

The server reads files directly — their contents never enter Claude's context.

| Tool | Key params |
|---|---|
| `ollama_review_file` | `file_path`, `focus` |
| `ollama_explain_file` | `file_path`, `context` |
| `ollama_analyze_files` | `file_paths`, `task` |
| `ollama_generate_code_with_context` | `prompt`, `language`, `context_files`, `ordering` |

`ollama_generate_code_with_context` accepts `ordering: "context_first"` (default, better for style-matching) or `"task_first"` (better for filtering large contexts).

All tools accept an optional `model` parameter to override the default per-call.

## Development

```bash
git clone https://github.com/adamlogan73/ollama-claude
cd ollama-claude
uv sync
uv run pytest
```
