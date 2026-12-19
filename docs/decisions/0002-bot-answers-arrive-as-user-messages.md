# 0002: Pass `bot-answer:` rows through as user messages, for now

- **Status:** Accepted. Revisit at M4.
- **Date:** 2026-12-20
- **Milestone:** M1

## Context
When a Bot hands work to another with `message_bot`, OpenBot writes the answer into the asking conversation as a message with id `bot-answer:<bot>:<run>` (OpenBot `docs/architecture.md`, "One Bot handing work to another"). With ADK, the example had to fold these rows into the newest user message by hand, because the adapter passed only the newest message. The spec (§6) asked M1 to verify how Pydantic AI handles them.

A prototype and `tests/test_agui_contract.py::test_the_whole_conversation_reaches_the_model` show that Pydantic AI's adapter passes **every** message, including `bot-answer:` rows and OpenBot's `<openbot_working_rules>` message, to the model as user prompts.

## Decision
No input-shaping layer (`openbot.py`) in M1. Rows reach the model as they arrive.

## Consequences
- Less code, and nothing to drift from OpenBot's format.
- **Open risk (prompt injection):** another Bot's answer is presented to the model as a user turn, not as quoted data. In M4, when the Product Manager reads the Engineer's answers, decide whether to wrap `bot-answer:` rows as quoted data (spec SEC-2). The verdicts themselves will come from the store (M3), not from these messages, which limits the impact.
