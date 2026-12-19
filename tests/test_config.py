import pytest

from triage_crew.config import DEFAULT_MODEL, ConfigError, Settings

KEY = "k" * 32


def test_refuses_to_start_without_a_key() -> None:
    with pytest.raises(ConfigError, match="BOT_KEY is not set"):
        Settings.from_env({})


def test_refuses_a_short_key() -> None:
    with pytest.raises(ConfigError, match="too short"):
        Settings.from_env({"BOT_KEY": "short"})


def test_model_must_name_a_provider() -> None:
    with pytest.raises(ConfigError, match="provider:model"):
        Settings.from_env({"BOT_KEY": KEY, "MODEL": "claude-opus-5-5"})


def test_the_builtin_test_model_is_allowed() -> None:
    assert Settings.from_env({"BOT_KEY": KEY, "MODEL": "test"}).model == "test"


def test_defaults() -> None:
    s = Settings.from_env({"BOT_KEY": KEY})
    assert s.model == DEFAULT_MODEL
    assert s.debug_runs is False
    assert (s.host, s.port) == ("127.0.0.1", 8000)


def test_reads_every_setting() -> None:
    s = Settings.from_env(
        {
            "BOT_KEY": KEY,
            "MODEL": "openai:some-model",
            "MODEL_CONTEXT_TOKENS": "1000000",
            "RUN_TIMEOUT_SECONDS": "60",
            "REQUEST_LIMIT": "5",
            "DEBUG_RUNS": "true",
            "HOST": "0.0.0.0",
            "PORT": "9000",
        }
    )
    assert s.model == "openai:some-model"
    assert s.context_tokens == 1_000_000
    assert s.run_timeout_seconds == 60
    assert s.request_limit == 5
    assert s.debug_runs is True
    assert (s.host, s.port) == ("0.0.0.0", 9000)


@pytest.mark.parametrize(
    ("name", "value"), [("PORT", "abc"), ("REQUEST_LIMIT", "0"), ("RUN_TIMEOUT_SECONDS", "-1")]
)
def test_invalid_numbers_are_config_errors(name: str, value: str) -> None:
    with pytest.raises(ConfigError):
        Settings.from_env({"BOT_KEY": KEY, name: value})
