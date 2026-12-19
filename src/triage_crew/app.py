"""The HTTP service: one AG-UI endpoint per Bot, plus `/health`.

Routes:
- `GET  /health`                 open; lists the Bot paths.
- `POST /<bot>`                  AG-UI run endpoint (key required).
- `GET  /<bot>/capabilities`     what this endpoint declares to OpenBot (key required).

The server keeps no conversation state. Each AG-UI request carries the conversation, and a call to
one of OpenBot's tools ends the run; OpenBot runs the tool and sends the result in the next run.
See docs/architecture.md.
"""

from __future__ import annotations

import logging
from collections.abc import Sequence
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response
from pydantic_ai import Agent
from pydantic_ai.exceptions import UserError
from pydantic_ai.models import Model
from pydantic_ai.ui.ag_ui import AGUIAdapter
from pydantic_ai.usage import UsageLimits

from triage_crew import __version__
from triage_crew.bots import BOTS, BotSpec, build_agent
from triage_crew.config import ConfigError, Settings
from triage_crew.run_log import log_run_input
from triage_crew.security import require_key

log = logging.getLogger("triage_crew")


def capabilities_document(settings: Settings) -> dict[str, Any]:
    """The `custom` capabilities OpenBot reads from `GET <endpoint>/capabilities`.

    Only `openbot.contextWindow` for now. `openbot.modelGateway` (spec §6.2) and
    `openbot.clientExecutedTools` are deliberately not declared yet; see docs/roadmap.md.
    """
    return {"custom": {"openbot.contextWindow": {"tokens": settings.context_tokens}}}


def create_app(
    settings: Settings,
    *,
    bots: Sequence[BotSpec] = BOTS,
    model: Model | str | None = None,
) -> FastAPI:
    """Build the service. `model` overrides `settings.model`, which is how tests inject a fake."""
    slugs = [bot.slug for bot in bots]
    if len(set(slugs)) != len(slugs):
        raise ConfigError(f"Two Bots share a slug: {slugs}")

    app = FastAPI(title="Triage Crew", version=__version__)

    @app.get("/health")
    async def health() -> dict[str, Any]:
        return {"ok": True, "version": __version__, "bots": [f"/{slug}" for slug in slugs]}

    for spec in bots:
        try:
            agent = build_agent(spec, model if model is not None else settings.model)
        except UserError as e:  # e.g. the provider's API key is missing
            raise ConfigError(
                f"Cannot build Bot {spec.slug!r} with MODEL={settings.model!r}: {e}"
            ) from e
        _add_bot_routes(app, spec, agent, settings)
    return app


def _add_bot_routes(
    app: FastAPI, spec: BotSpec, agent: Agent[None, str], settings: Settings
) -> None:
    # A function per Bot, not a loop body, so each route closes over its own agent.
    usage_limits = UsageLimits(request_limit=settings.request_limit)

    async def run(request: Request) -> Response:
        require_key(request, settings.bot_key)
        if settings.debug_runs:
            log_run_input(spec.slug, await request.body())
        return await AGUIAdapter.dispatch_request(
            request,
            agent=agent,
            # OpenBot sends the Bot's role and tool guidance as system messages; let them through.
            # Safe only because require_key ran first.
            manage_system_prompt="client",
            usage_limits=usage_limits,
            timeout=settings.run_timeout_seconds,
        )

    async def capabilities(request: Request) -> JSONResponse:
        require_key(request, settings.bot_key)
        return JSONResponse(capabilities_document(settings))

    app.add_api_route(f"/{spec.slug}", run, methods=["POST"], name=f"{spec.slug}:run")
    app.add_api_route(
        f"/{spec.slug}/capabilities",
        capabilities,
        methods=["GET"],
        name=f"{spec.slug}:capabilities",
    )
