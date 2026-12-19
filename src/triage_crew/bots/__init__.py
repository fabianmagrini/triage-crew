"""The Bots this service serves. Add a Bot by writing its `BotSpec` and listing it in `BOTS`."""

from triage_crew.bots.base import BotSpec, build_agent
from triage_crew.bots.echo import ECHO

BOTS: tuple[BotSpec, ...] = (ECHO,)

__all__ = ["BOTS", "BotSpec", "build_agent"]
