import json
import logging

import httpx
import pytest

from tests.conftest import BOT_KEY
from tests.support.agui import load_run_input, post_run
from tests.support.scripted_model import ScriptedModel
from triage_crew.app import create_app
from triage_crew.config import Settings
from triage_crew.run_log import summarize_run_input


def test_summary_has_structure_and_no_content() -> None:
    body = load_run_input("openbot_first_turn.json", "my secret is hunter2")
    summary = summarize_run_input(json.dumps(body).encode())
    assert summary["messages"][0]["id"] == "standing-role:bot-echo"
    assert summary["tools"] == ["computer_run_command"]
    assert summary["context"] == ["OpenBot person instructions"]
    dumped = json.dumps(summary)
    for secret in ("hunter2", "ROLE-MARKER-7", "Keep answers short"):
        assert secret not in dumped


@pytest.mark.parametrize(
    ("body", "key"), [(b"not json", "invalid_json"), (b"[1]", "invalid_shape")]
)
def test_summary_survives_bad_input(body: bytes, key: str) -> None:
    assert key in summarize_run_input(body)


async def _run(settings: Settings, model: ScriptedModel) -> None:
    app = create_app(settings, model=model.model)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://t") as c:
        r, _ = await post_run(c, "/echo", load_run_input("openbot_first_turn.json", "hi"), BOT_KEY)
        assert r.status_code == 200


async def test_runs_are_logged_only_with_debug_runs(
    caplog: pytest.LogCaptureFixture, model: ScriptedModel
) -> None:
    caplog.set_level(logging.INFO, logger="triage_crew.runs")
    await _run(Settings(bot_key=BOT_KEY, model="test"), model)
    assert not caplog.records
    await _run(Settings(bot_key=BOT_KEY, model="test", debug_runs=True), model)
    assert any(
        "bot=echo" in r.getMessage() and "standing-role:bot-echo" in r.getMessage()
        for r in caplog.records
    )
