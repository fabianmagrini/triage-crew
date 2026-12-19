"""Helpers to drive the service the way OpenBot does: POST an AG-UI run, read the SSE events."""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

import httpx

FIXTURES = Path(__file__).parent.parent / "fixtures"


def load_run_input(name: str, prompt: str) -> dict[str, Any]:
    """A recorded-shape OpenBot run input, with the person's latest message set to `prompt`."""
    data: dict[str, Any] = json.loads((FIXTURES / name).read_text())
    data = copy.deepcopy(data)
    last = data["messages"][-1]
    last["content"] = last["content"].replace("PROMPT-PLACEHOLDER", prompt)
    return data


def parse_sse(text: str) -> list[dict[str, Any]]:
    return [json.loads(line[5:]) for line in text.splitlines() if line.startswith("data:")]


async def post_run(
    client: httpx.AsyncClient, path: str, body: dict[str, Any], key: str | None
) -> tuple[httpx.Response, list[dict[str, Any]]]:
    headers = {"accept": "text/event-stream"}
    if key is not None:
        headers["authorization"] = f"Bearer {key}"
    response = await client.post(path, json=body, headers=headers)
    events = parse_sse(response.text) if response.status_code == 200 else []
    return response, events


def event_types(events: list[dict[str, Any]]) -> list[str]:
    return [e["type"] for e in events]
