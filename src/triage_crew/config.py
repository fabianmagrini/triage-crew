"""Service settings, read once from the environment.

Every setting has one place: here. Code takes a `Settings` object; it never reads `os.environ`
itself, so tests build settings directly and nothing depends on the process environment.
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass

DEFAULT_MODEL = "anthropic:claude-opus-5-5"


class ConfigError(ValueError):
    """A setting is missing or invalid. The service refuses to start."""


@dataclass(frozen=True, slots=True)
class Settings:
    bot_key: str
    """Shared secret OpenBot sends as the Authorization header on every request."""

    model: str = DEFAULT_MODEL
    """A Pydantic AI model string, `provider:model`, or `test` for Pydantic AI's built-in fake
    model (no key, no network; for smoke-testing the wiring)."""

    context_tokens: int = 200_000
    """Context window advertised to OpenBot through `openbot.contextWindow`."""

    run_timeout_seconds: float = 3300.0
    """Longest a single agent run may take before it is cancelled."""

    request_limit: int = 50
    """Most model requests in one run. OpenBot tool calls end a run, so runs stay short."""

    debug_runs: bool = False
    """Log a summary (ids, roles, tool names; never content) of what OpenBot sends."""

    host: str = "127.0.0.1"
    port: int = 8000

    def __post_init__(self) -> None:
        if not self.bot_key.strip():
            raise ConfigError("BOT_KEY is not set: refusing to start an open endpoint.")
        if len(self.bot_key.strip()) < 16:
            raise ConfigError(
                "BOT_KEY is too short: use at least 16 characters (openssl rand -hex 32)."
            )
        if ":" not in self.model and self.model != "test":
            raise ConfigError(f"MODEL must look like 'provider:model', got {self.model!r}.")
        for name in ("context_tokens", "run_timeout_seconds", "request_limit", "port"):
            if getattr(self, name) <= 0:
                raise ConfigError(f"{name.upper()} must be positive.")

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> Settings:
        """Build settings from environment variables (or any mapping, for tests)."""
        env = os.environ if env is None else env
        try:
            return cls(
                bot_key=env.get("BOT_KEY", ""),
                model=env.get("MODEL", DEFAULT_MODEL),
                context_tokens=int(env.get("MODEL_CONTEXT_TOKENS", "200000")),
                run_timeout_seconds=float(env.get("RUN_TIMEOUT_SECONDS", "3300")),
                request_limit=int(env.get("REQUEST_LIMIT", "50")),
                debug_runs=env.get("DEBUG_RUNS", "").strip().lower() in {"1", "true", "yes"},
                host=env.get("HOST", "127.0.0.1"),
                port=int(env.get("PORT", "8000")),
            )
        except ValueError as e:
            if isinstance(e, ConfigError):
                raise
            raise ConfigError(f"Invalid setting: {e}") from e
