"""CLI for agent-tool-router."""

from __future__ import annotations

import argparse
import json

from . import __version__
from .core import ToolRouter, ToolSpec


def default_router():
    router = ToolRouter()
    router.register(
        ToolSpec(
            "web_search",
            "Search the web for current information",
            ("search", "web", "lookup"),
            ("query",),
            ("research",),
        )
    )
    router.register(
        ToolSpec("read_file", "Read a text file from disk", ("read", "file"), ("path",), ("local",))
    )
    router.register(
        ToolSpec(
            "run_sql",
            "Run a read-only SQL query",
            ("sql", "database", "query"),
            ("sql",),
            ("data",),
        )
    )
    router.register(
        ToolSpec(
            "send_email",
            "Send an email message",
            ("email", "mail", "send"),
            ("to", "subject", "body"),
            ("comms",),
        )
    )
    return router


def build_parser():
    p = argparse.ArgumentParser(
        prog="agent-tool-router", description="Select top-K tools for an intent."
    )
    p.add_argument("intent")
    p.add_argument("--top-k", type=int, default=3)
    p.add_argument("--arg", action="append", default=[], help="available argument name")
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    scored = default_router().route(args.intent, top_k=args.top_k, available_args=set(args.arg))
    if args.json:
        print(json.dumps([s.to_dict() for s in scored], indent=2))
    else:
        for item in scored:
            print(f"{item.tool.name}: {item.score:.1f} ({'; '.join(item.reasons)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
