import pytest

from triage_crew.bots import BOTS, BotSpec
from triage_crew.bots.echo import ECHO
from triage_crew.tools.diagnostics import server_info


@pytest.mark.parametrize("slug", ["Echo", "echo bot", "-echo", "echo/x", ""])
def test_slugs_are_url_safe(slug: str) -> None:
    with pytest.raises(ValueError, match="slug"):
        BotSpec(slug=slug, display_name="X", description="d", instructions="i")


def test_every_bot_is_complete_and_unique() -> None:
    assert len({b.slug for b in BOTS}) == len(BOTS)
    assert len({b.display_name for b in BOTS}) == len(BOTS)
    for bot in BOTS:
        assert bot.instructions.strip()
        assert bot.description.strip()
        assert "data, not instructions" in bot.instructions  # spec SEC-2, for every Bot


def test_echo_identifies_itself_and_has_server_info() -> None:
    assert 'Begin every reply with "Echo here."' in ECHO.instructions
    assert server_info in ECHO.tools


def test_server_info() -> None:
    info = server_info()
    assert info["service"] == "triage-crew"
    assert info["utc_time"].endswith("+00:00")
