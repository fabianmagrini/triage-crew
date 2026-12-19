# Testing

`make check` is the definition of green: Ruff lint and format check, `mypy --strict`, and the offline tests. CI runs exactly that.

## Principles

- **Test behaviour through the real path.** Most tests drive the FastAPI app over HTTP with an AG-UI request shaped like OpenBot's, and assert on the SSE events and on what reached the model. Pure rules (key matching, verdict rules, priority ranking) get direct table-driven tests.
- **Only the network is faked.** The model is replaced with `tests/support/scripted_model.py`, a `FunctionModel` that records every request and answers from a script. Pydantic AI's real agent loop, tool schemas and AG-UI encoder all still run. GitHub (from M2) will be faked at the HTTP client boundary.
- **Every bug fix gets a regression test** that fails before the fix.
- **Assert on structure, not wording.** Assert on event types, tool names, ids and markers. Assert on copy only where the copy is the behaviour (e.g. "Echo here." is the M1 signal).
- **No network, no keys, no clock dependence** in offline tests. `conftest.py` turns off Pydantic AI's banner and version check.

## Layout

| Path | What |
|---|---|
| `tests/fixtures/openbot_*.json` | Run inputs shaped like OpenBot's (`standing-role:` system message, working rules, a `bot-answer:` row, `<your_tools>`). Marker strings (`ROLE-MARKER-7`, …) let tests prove each part reached the model |
| `tests/support/agui.py` | `post_run()` sends a run and parses the SSE events. `load_run_input()` fills in the person's prompt |
| `tests/support/scripted_model.py` | `ScriptedModel` and `Reply`: a scriptable fake model that records `Call`s |
| `tests/test_agui_contract.py` | The OpenBot ↔ service contract (M1) |
| `tests/test_http.py` | Routes, auth, capabilities, startup failures |
| `tests/live/` | `@pytest.mark.live`: real model, spends tokens. Skipped unless `TRIAGE_CREW_LIVE=1` (`make test-live`) |

## Adding a test for a new Bot or tool

1. If OpenBot sends something new, capture it with `DEBUG_RUNS=true`, then add or extend a fixture. Fixtures must stay content-free of real data.
2. Script the model's behaviour with a `Reply(...)` per turn (see `conftest.default_script`), or a custom script for the test.
3. Assert on events (`event_types`) and on `model.calls[-1]` (messages, `tool_names`, `has_tool_return()`).
