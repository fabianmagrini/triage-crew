"""Live check against a real model (spends tokens). Run with: make test-live

Needs TRIAGE_CREW_LIVE=1, MODEL (default anthropic:claude-opus-5-5) and that provider's API key.
"""

import os

import httpx
import pytest

from tests.support.agui import load_run_input, post_run
from triage_crew.app import create_app
from triage_crew.config import DEFAULT_MODEL, Settings

KEY = "live-test-key-0123456789"


@pytest.mark.live
async def test_a_real_model_follows_the_echo_instructions() -> None:
    app = create_app(Settings(bot_key=KEY, model=os.environ.get("MODEL", DEFAULT_MODEL)))
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://t", timeout=120
    ) as c:
        r, events = await post_run(
            c, "/echo", load_run_input("openbot_first_turn.json", "Are you there?"), KEY
        )
    assert r.status_code == 200
    text = "".join(e.get("delta", "") for e in events if e["type"] == "TEXT_MESSAGE_CONTENT")
    assert text.strip().startswith("Echo here.")
