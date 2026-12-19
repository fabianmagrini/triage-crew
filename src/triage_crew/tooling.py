"""Shared rules for the service's own tools (spec §5.1).

Tools return errors as results instead of raising, so one failure never ends a run: the model
reads the error and carries on. `safe_tool` is the safety net for anything a tool did not catch.
`ModelRetry` is let through on purpose: it is how a tool asks the model to fix its arguments.
"""

from __future__ import annotations

import functools
import inspect
import logging
from collections.abc import Awaitable, Callable
from typing import Any, TypedDict, cast

from pydantic_ai import ModelRetry

log = logging.getLogger("triage_crew.tools")


class ToolError(TypedDict):
    error: str
    hint: str


def tool_error(error: str, hint: str = "") -> ToolError:
    """The one shape every tool uses to report a failure to the model."""
    return {"error": error, "hint": hint}


def safe_tool[F: Callable[..., Any]](fn: F) -> F:
    """Wrap a tool so an unexpected exception comes back to the model as a `ToolError`.

    Keeps the wrapped function's name, docstring and signature, which Pydantic AI uses to build
    the tool's schema and description.
    """

    def report(e: Exception) -> ToolError:
        log.exception("tool %s failed", fn.__name__)
        return tool_error(
            f"{fn.__name__} failed: {type(e).__name__}: {e}",
            "Report this failure in one line and carry on with the next step.",
        )

    if inspect.iscoroutinefunction(fn):
        async_fn = cast(Callable[..., Awaitable[Any]], fn)

        @functools.wraps(fn)
        async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
            try:
                return await async_fn(*args, **kwargs)
            except ModelRetry:
                raise
            except Exception as e:
                return report(e)

        return cast(F, async_wrapper)

    @functools.wraps(fn)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        try:
            return fn(*args, **kwargs)
        except ModelRetry:
            raise
        except Exception as e:
            return report(e)

    return cast(F, wrapper)
