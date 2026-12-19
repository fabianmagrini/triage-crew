from __future__ import annotations

import os

# Before Pydantic AI is imported anywhere: no banner, and no daily version check over the network.
os.environ.setdefault("PYDANTIC_AI_NO_BANNER", "1")
os.environ.setdefault("PYDANTIC_AI_NO_VERSION_CHECK", "1")

from collections.abc import AsyncIterator

import httpx
import pytest
from fastapi import FastAPI
from pydantic_ai.messages import ModelMessage, ModelRequest, ToolReturnPart
from pydantic_ai.models.function import AgentInfo

from tests.support.scripted_model import Reply, ScriptedModel, latest_user_text
from triage_crew.app import create_app
from triage_crew.config import Settings

BOT_KEY = "test-key-0123456789abcdef"


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    if os.environ.get("TRIAGE_CREW_LIVE") == "1":
        return
    skip = pytest.mark.skip(reason="live test: set TRIAGE_CREW_LIVE=1 and a model API key")
    for item in items:
        if "live" in item.keywords:
            item.add_marker(skip)


@pytest.fixture
def settings() -> Settings:
    return Settings(bot_key=BOT_KEY, model="test")


def default_script(messages: list[ModelMessage], info: AgentInfo) -> Reply:
    """Echo-like behaviour driven by keywords in the person's latest message."""
    last = messages[-1]
    if isinstance(last, ModelRequest) and any(isinstance(p, ToolReturnPart) for p in last.parts):
        return Reply(text="Echo here. Got the tool result.")
    text = latest_user_text(messages)
    if "run uname" in text:
        return Reply(tool="computer_run_command", args={"command": "uname -a"})
    if "server info" in text:
        return Reply(tool="server_info")
    return Reply(text="Echo here.")


@pytest.fixture
def model() -> ScriptedModel:
    return ScriptedModel(default_script)


@pytest.fixture
def app(settings: Settings, model: ScriptedModel) -> FastAPI:
    return create_app(settings, model=model.model)


@pytest.fixture
async def client(app: FastAPI) -> AsyncIterator[httpx.AsyncClient]:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://triage-crew.test") as c:
        yield c
