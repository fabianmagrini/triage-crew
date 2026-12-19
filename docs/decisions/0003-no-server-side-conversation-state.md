# 0003: No server-side conversation state. Durable work state goes in a store

- **Status:** Accepted
- **Date:** 2026-12-20
- **Milestone:** M1

## Context
Each AG-UI request from OpenBot carries the conversation. A call to an OpenBot tool ends the run, and OpenBot sends the result in the next run. The reference example kept ADK sessions and review verdicts in process memory, which forced a single instance and lost everything on restart.

## Decision
- Use `manage_message_history="client"` (the adapter default). The service holds no session or conversation store.
- Anything that must outlive a run (reviews, expected PRs, verdicts, events) goes in SQLite from M3 (spec §5.4), never in module-level variables.

## Consequences
- Restarts and redeploys are safe for conversations.
- `tests/test_agui_contract.py::test_the_next_run_carries_openbots_tool_result` holds the round trip.
- M3 must add the store before any cross-run work (the Product Manager's wait in M4) is built.
