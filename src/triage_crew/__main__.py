"""`python -m triage_crew` / `triage-crew`: run the service with uvicorn.

Settings come from the environment (see .env.example).
"""

from __future__ import annotations

import logging
import sys

import uvicorn

from triage_crew.app import create_app
from triage_crew.config import ConfigError, Settings


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    try:
        settings = Settings.from_env()
        app = create_app(settings)
    except ConfigError as e:
        print(f"triage-crew: {e}", file=sys.stderr)
        raise SystemExit(2) from e
    uvicorn.run(app, host=settings.host, port=settings.port)


if __name__ == "__main__":
    main()
