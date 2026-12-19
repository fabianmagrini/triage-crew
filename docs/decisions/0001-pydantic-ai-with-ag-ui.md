# 0001: Pydantic AI with its AG-UI adapter, in client system-prompt mode

- **Status:** Accepted
- **Date:** 2026-12-20
- **Milestone:** M1

## Context
OpenBot connects any agent that speaks AG-UI. The reference example (`ai_pr_review_agent_team`) used Google ADK + `ag-ui-adk`. That path is Gemini-first, other models go through LiteLLM, and it needed about 70 lines of workarounds (dropped partial tool-call arguments, duplicated text) plus manual input shaping. OpenBot's `docs/agent-frameworks.md` documents Pydantic AI and ships `examples/pydantic-ai-bot`. Pydantic AI's AG-UI adapter **removes every client system message unless `manage_system_prompt="client"`**, and OpenBot sends the Bot's role as a system message.

## Decision
- Use `pydantic_ai.ui.ag_ui.AGUIAdapter.dispatch_request` (pydantic-ai-slim ≥ 2.83) for every Bot endpoint, with `manage_system_prompt="client"`.
- Put each Bot's own text in `Agent(instructions=...)`. In client mode an agent `system_prompt` would not be added, but `instructions` always is.
- Check the Bot Key **before** dispatching. Client mode turns the caller's system messages into instructions, so only OpenBot may be the caller.
- Default model `anthropic:claude-opus-5-5`, configurable through `MODEL` (any Pydantic AI `provider:model`, or `test`).

## Consequences
- Any provider works natively. No LiteLLM.
- Tool arguments are validated by Pydantic, and bad calls go back to the model to fix.
- A prototype and `tests/test_agui_contract.py` confirmed: the role arrives as a system prompt, the whole conversation is passed, OpenBot tool calls end the run, and server tools run in-process.
- We depend on Pydantic AI's AG-UI adapter behaviour. `uv.lock` pins it, and the contract tests catch regressions on upgrade.
