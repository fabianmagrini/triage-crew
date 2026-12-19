import pytest
from pydantic_ai import Agent, ModelRetry

from triage_crew.tooling import safe_tool, tool_error


def test_tool_error_shape() -> None:
    assert tool_error("boom", "try again") == {"error": "boom", "hint": "try again"}


def test_a_sync_exception_becomes_a_result() -> None:
    def explode(n: int) -> int:
        """Docs."""
        raise RuntimeError(f"bad {n}")

    result = safe_tool(explode)(3)
    assert result["error"] == "explode failed: RuntimeError: bad 3"
    assert result["hint"]


async def test_an_async_exception_becomes_a_result() -> None:
    async def explode() -> int:
        raise ValueError("nope")

    result = await safe_tool(explode)()
    assert result["error"] == "explode failed: ValueError: nope"


@pytest.mark.parametrize("is_async", [False, True])
async def test_model_retry_passes_through(is_async: bool) -> None:
    if is_async:

        async def fix_me() -> None:
            raise ModelRetry("use a PR number from this review")

        with pytest.raises(ModelRetry):
            await safe_tool(fix_me)()
    else:

        def fix_me_sync() -> None:
            raise ModelRetry("use a PR number from this review")

        with pytest.raises(ModelRetry):
            safe_tool(fix_me_sync)()


def test_wrapping_keeps_the_schema_pydantic_ai_builds() -> None:
    def lookup(number: int, repo: str = "o/r") -> str:
        """Look up a pull request.

        Args:
            number: The pull request number.
            repo: owner/name.
        """
        return repo

    plain = Agent("test", tools=[lookup])._function_toolset.tools["lookup"]
    wrapped = Agent("test", tools=[safe_tool(lookup)])._function_toolset.tools["lookup"]
    assert wrapped.function_schema.json_schema == plain.function_schema.json_schema
    assert wrapped.description == plain.description
