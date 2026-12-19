"""What a Bot is in this service, and how one becomes a Pydantic AI agent.

A Bot is data (`BotSpec`): its path, instructions and own tools. `build_agent` is the only place
that turns a spec into an `Agent`, so every Bot gets the same rules: tools wrapped in `safe_tool`,
role text in `instructions` (the agent runs in `manage_system_prompt="client"` mode, where an
agent `system_prompt` would not be added).
"""

from __future__ import annotations

import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from typing import Any

from pydantic_ai import Agent
from pydantic_ai.models import Model

from triage_crew.tooling import safe_tool

_SLUG = re.compile(r"^[a-z][a-z0-9-]*$")


@dataclass(frozen=True, slots=True)
class BotSpec:
    slug: str
    """URL path segment: the Bot is served at `/<slug>` and `/<slug>/capabilities`."""

    display_name: str
    """The name to give the Bot in OpenBot. Other Bots find it by this name."""

    description: str
    instructions: str
    tools: Sequence[Callable[..., Any]] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        if not _SLUG.match(self.slug):
            raise ValueError(f"Bot slug must be lowercase words joined by '-', got {self.slug!r}")


def build_agent(spec: BotSpec, model: Model | str) -> Agent[None, str]:
    return Agent(
        model,
        name=spec.slug.replace("-", "_"),
        description=spec.description,
        instructions=spec.instructions,
        tools=[safe_tool(tool) for tool in spec.tools],
    )
