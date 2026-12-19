# Architecture

How Triage Crew is put together today (M1), and where each later milestone plugs in. The target design is [spec.md](spec.md) §3; this page describes what the code does now.

## One request, start to finish

```
OpenBot ──POST /echo (AG-UI RunAgentInput, Authorization: Bearer <BOT_KEY>)──► app.py: run()
   1. security.require_key()           401 unless the Bot Key matches (constant time)
   2. run_log.log_run_input()          only with DEBUG_RUNS: ids, roles, tool names; no content
   3. AGUIAdapter.dispatch_request()   Pydantic AI: request → agent run → SSE stream of AG-UI events
        manage_system_prompt="client"  OpenBot's role (system message) reaches the model
        usage_limits, timeout          from Settings
   ◄── text/event-stream: RUN_STARTED … TEXT_MESSAGE_* / TOOL_CALL_* … RUN_FINISHED
```

### Two kinds of tools

| Kind | Where defined | Who runs it | What the stream shows |
|---|---|---|---|
| **Server tools** (ours) | `src/triage_crew/tools/`, listed on a `BotSpec` | This process, in the same run | `TOOL_CALL_START/ARGS/END`, then `TOOL_CALL_RESULT`, then the model continues |
| **OpenBot tools** (`computer_run_command`, `message_bot`, artifacts, `generateSandboxedUi`, …) | Sent by OpenBot in each request's `tools` | OpenBot, through its policy gateway and approvals | `TOOL_CALL_START/ARGS/END`, then `RUN_FINISHED`. The **run ends**, and OpenBot sends the result in the next run as a `role: "tool"` message |

This is why the server keeps **no conversation state**. Every request carries the conversation, and the agent is rebuilt from it ([ADR 0003](decisions/0003-no-server-side-conversation-state.md)). State that must outlive a run, such as reviews and verdicts, goes in a store (SQLite from M3), never in memory.

## Modules

```
src/triage_crew/
├── __main__.py      entry point: Settings.from_env() → create_app() → uvicorn
├── app.py           create_app(): /health, and per Bot: POST /<slug>, GET /<slug>/capabilities
├── config.py        Settings: the only reader of environment variables; validates and fails fast
├── security.py      Bot Key check (Bearer or bare, hmac.compare_digest)
├── run_log.py       DEBUG_RUNS summary of a RunAgentInput, content-free
├── tooling.py       safe_tool (exceptions → {"error","hint"} results), tool_error()
├── bots/
│   ├── base.py      BotSpec (data) + build_agent() (the one place a spec becomes an Agent)
│   ├── echo.py      M1 diagnostic Bot
│   └── __init__.py  BOTS registry
└── tools/
    └── diagnostics.py   server_info
```

### Dependency rules

- `config` and `tooling` import nothing from the package. `tools/*` import only `tooling` and the standard library. `bots/*` import `tools` and `tooling`. `app` imports everything. Nothing imports `app` except `__main__` and tests.
- Code receives a `Settings` object. **Only `config.py` reads `os.environ`.**
- A Bot is **data** (`BotSpec`). Adding a Bot means writing a spec and listing it in `bots/__init__.py:BOTS`. Routes and agent building are generic.
- Tools are **plain functions** with typed arguments and docstrings, which become the model's tool schema and description. They are wrapped in `safe_tool` only in `build_agent`, so tests call them directly.

## Security properties (today)

| Property | Where |
|---|---|
| The service won't start without `BOT_KEY` (≥ 16 chars), or with an unusable `MODEL` or a missing provider key | `config.py`, `app.create_app` |
| Every Bot route requires the key, and an unauthenticated request never reaches the model | `security.require_key`, tested in `tests/test_http.py` |
| OpenBot's system messages become instructions **only** after the key check | `app.run` order, ADR 0001 |
| Debug logs never contain message text | `run_log.py`, tested |
| Every Bot's instructions treat message and tool text as data, not instructions (spec SEC-2) | `tests/test_bots.py` enforces it |

## Where later milestones plug in

| Milestone | Adds |
|---|---|
| M2 | `tools/github.py` (read-only), `bots/engineer.py` |
| M3 | `store.py` (SQLite) and `tools/reviews.py` (verdict rules in code) |
| M4 | `bots/product_manager.py`, `wait_for_review` |
| M5 | `tools/board.py` + `board/` assets, `lanes.py` |
| M6 | `bots/reporter.py` |
| M7 | `Dockerfile`, deploy script, routine |
