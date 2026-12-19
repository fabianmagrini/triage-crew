"""Diagnostic tools. `server_info` proves a server-side tool runs in-process (M1)."""

from __future__ import annotations

import platform
from datetime import UTC, datetime
from typing import TypedDict

from triage_crew import __version__


class ServerInfo(TypedDict):
    service: str
    version: str
    python: str
    utc_time: str


def server_info() -> ServerInfo:
    """Report which Triage Crew service answered and its current UTC time.

    Use it when the person asks whether the service is up, which version runs, or what time the
    server has.
    """
    return {
        "service": "triage-crew",
        "version": __version__,
        "python": platform.python_version(),
        "utc_time": datetime.now(UTC).isoformat(timespec="seconds"),
    }
