"""The HTTP surface: what is open, what needs the Bot Key, what /capabilities declares."""

import httpx
import pytest

from tests.conftest import BOT_KEY
from tests.support.agui import load_run_input, post_run
from tests.support.scripted_model import ScriptedModel
from triage_crew.app import create_app
from triage_crew.bots import BotSpec
from triage_crew.config import ConfigError, Settings


async def test_health_is_open_and_lists_the_bots(client: httpx.AsyncClient) -> None:
    r = await client.get("/health")
    assert r.status_code == 200
    assert r.json()["ok"] is True
    assert r.json()["bots"] == ["/echo"]


@pytest.mark.parametrize("key", [None, "wrong-key-0123456789"])
async def test_runs_need_the_key_and_never_reach_the_model(
    client: httpx.AsyncClient, model: ScriptedModel, key: str | None
) -> None:
    r, _ = await post_run(client, "/echo", load_run_input("openbot_first_turn.json", "hi"), key)
    assert r.status_code == 401
    assert model.calls == []


@pytest.mark.parametrize("key", [None, "wrong-key-0123456789"])
async def test_capabilities_need_the_key(client: httpx.AsyncClient, key: str | None) -> None:
    headers = {} if key is None else {"authorization": f"Bearer {key}"}
    r = await client.get("/echo/capabilities", headers=headers)
    assert r.status_code == 401


async def test_capabilities_declare_the_context_window(
    client: httpx.AsyncClient, settings: Settings
) -> None:
    r = await client.get("/echo/capabilities", headers={"authorization": f"Bearer {BOT_KEY}"})
    assert r.status_code == 200
    assert r.json() == {"custom": {"openbot.contextWindow": {"tokens": settings.context_tokens}}}


async def test_a_malformed_run_is_rejected_not_crashed(client: httpx.AsyncClient) -> None:
    r = await client.post(
        "/echo", json={"nonsense": True}, headers={"authorization": f"Bearer {BOT_KEY}"}
    )
    assert r.status_code == 422


def test_two_bots_cannot_share_a_path(settings: Settings, model: ScriptedModel) -> None:
    bot = BotSpec(slug="same", display_name="A", description="d", instructions="i")
    with pytest.raises(ConfigError, match="share a slug"):
        create_app(settings, bots=[bot, bot], model=model.model)


def test_a_missing_provider_key_stops_startup(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    settings = Settings(bot_key=BOT_KEY, model="anthropic:claude-opus-5-5")
    with pytest.raises(ConfigError, match="Cannot build Bot 'echo'"):
        create_app(settings)
