"""Intent and schema based tool selection."""

from __future__ import annotations

import re
from dataclasses import dataclass

_TOKEN = re.compile(r"[a-z0-9]+")


@dataclass(frozen=True, slots=True)
class ToolSpec:
    name: str
    description: str = ""
    keywords: tuple[str, ...] = ()
    required_args: tuple[str, ...] = ()
    groups: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class ScoredTool:
    tool: ToolSpec
    score: float
    reasons: tuple[str, ...]

    def to_dict(self):
        return {
            "name": self.tool.name,
            "score": round(self.score, 3),
            "reasons": list(self.reasons),
        }


def _tokens(text):
    return set(_TOKEN.findall(text.lower()))


class ToolRouter:
    def __init__(self, tools=None):
        self.tools = list(tools or [])

    def register(self, tool):
        self.tools.append(tool)
        return tool

    def score_tool(self, tool, intent, available_args=None):
        intent_tokens = _tokens(intent)
        score = 0.0
        reasons = []
        desc_tokens = _tokens(tool.description)
        keyword_set = {k.lower() for k in tool.keywords}
        overlap = intent_tokens & desc_tokens
        if overlap:
            score += len(overlap) * 2.0
            reasons.append(f"description overlap: {', '.join(sorted(overlap))}")
        exact = intent_tokens & keyword_set
        if exact:
            score += len(exact) * 5.0
            reasons.append(f"keyword match: {', '.join(sorted(exact))}")
        if intent_tokens and tool.name.lower().replace("_", " ") in intent.lower():
            score += 4.0
            reasons.append("name mentioned in intent")
        if available_args is not None:
            provided = set(available_args)
            required = set(tool.required_args)
            if required.issubset(provided):
                score += 3.0
                reasons.append("required args available")
            elif required:
                missing = required - provided
                score -= len(missing) * 4.0
                reasons.append(f"missing args: {', '.join(sorted(missing))}")
        return ScoredTool(tool, score, tuple(reasons))

    def route(self, intent, top_k=5, available_args=None, group=None):
        candidates = [t for t in self.tools if group is None or group in t.groups]
        scored = [self.score_tool(t, intent, available_args) for t in candidates]
        scored.sort(key=lambda s: (-s.score, s.tool.name))
        return scored[: int(top_k)]

    def names(self, intent, top_k=5, available_args=None):
        return [s.tool.name for s in self.route(intent, top_k, available_args)]
