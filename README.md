# agent-tool-router

Intent and schema-based tool selector trimming large tool registries to top-K per turn.
A Python package for agentic AI systems and MCP servers that runs locally, with a test suite designed to pass completely offline.

## Problem

Sending hundreds of tool schemas every turn wastes context and confuses models. This router scores tools by intent keywords/description overlap and penalizes tools whose required arguments are unavailable.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Route an intent:

```bash
agent-tool-router "search the web for sqlite docs" --arg query --top-k 3
```

3. Register tools in code:

```python
from agent_tool_router import ToolRouter, ToolSpec

router = ToolRouter([ToolSpec("web_search", "Search the web", ("search",), ("query",))])
print(router.names("search the web", available_args={"query"}))
```

## Architecture

Scoring combines keyword exact matches, description token overlap, name mentions, and required-argument availability. Results are sorted deterministically and truncated to top-K, optionally within a group.

## Usage

CLI flags: positional `intent`, `--top-k`, repeated `--arg`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
