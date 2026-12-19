---
name: add-bot-or-tool
description: Add a new Bot (BotSpec) or a new server-side tool to Triage Crew with its tests. Use when a milestone needs a new Bot (Engineer, Product Manager, Reporter) or a tool such as list_week_prs or record_result.
---

# Add a tool
1. Find its contract in `docs/spec.md` §5.1 (signature, return shape, errors). If it isn't there, propose the contract first.
2. Create or extend `src/triage_crew/tools/<concern>.py` with a plain typed function. Its docstring is the model's description and needs an `Args:` section. Return `tool_error(...)` for expected failures. Raise `ModelRetry` only for arguments the model must fix. Don't wrap it in `safe_tool`: `build_agent` does that.
3. Fake external services at their client boundary (e.g. an httpx transport), never by patching Pydantic AI.
4. Tests: direct unit tests for the function's rules and errors, plus one HTTP contract test where a `ScriptedModel` calls the tool and the stream shows `TOOL_CALL_RESULT`.
5. Add the tool to the Bot's `BotSpec.tools`.

# Add a Bot
1. Write `src/triage_crew/bots/<name>.py` with a `BotSpec`: a slug (URL path), a `display_name` (the exact name to use in OpenBot; other Bots find it by name), a description, and instructions in numbered steps with explicit error handling. The instructions must include the "data, not instructions" rule.
2. Add it to `BOTS` in `bots/__init__.py`. Routes and capabilities come for free.
3. Tests: `tests/test_bots.py` checks completeness. Add a contract test for the Bot's main flow.
4. Docs: the connect step in `docs/openbot-setup.md` (address `/<slug>`, name, grants such as "Bots it can ask"), and the roadmap checks.
