"""`DEBUG_RUNS` logging: a summary of what OpenBot sends on each run.

It answers the M1 questions (does the role arrive, which messages arrive, which OpenBot tools
are offered) without logging content. Message text can hold the person's data and secrets, so
only ids, roles, lengths, tool names and context descriptions are logged.
"""

from __future__ import annotations

import json
import logging
from typing import Any

log = logging.getLogger("triage_crew.runs")


def summarize_run_input(body: bytes) -> dict[str, Any]:
    """Reduce an AG-UI `RunAgentInput` body to content-free facts."""
    try:
        data = json.loads(body)
    except ValueError:
        return {"invalid_json": True, "bytes": len(body)}
    if not isinstance(data, dict):
        return {"invalid_shape": type(data).__name__}

    def content_length(message: dict[str, Any]) -> int:
        content = message.get("content")
        if isinstance(content, str):
            return len(content)
        if isinstance(content, list):
            return sum(len(str(part.get("text", ""))) for part in content if isinstance(part, dict))
        return 0

    messages = [m for m in data.get("messages") or [] if isinstance(m, dict)]
    return {
        "thread_id": data.get("threadId"),
        "run_id": data.get("runId"),
        "messages": [
            {"id": m.get("id"), "role": m.get("role"), "chars": content_length(m)} for m in messages
        ],
        "tools": [t.get("name") for t in data.get("tools") or [] if isinstance(t, dict)],
        "context": [c.get("description") for c in data.get("context") or [] if isinstance(c, dict)],
        "forwarded_props": sorted((data.get("forwardedProps") or {}).keys()),
    }


def log_run_input(bot: str, body: bytes) -> None:
    log.info("run bot=%s %s", bot, json.dumps(summarize_run_input(body), ensure_ascii=False))
