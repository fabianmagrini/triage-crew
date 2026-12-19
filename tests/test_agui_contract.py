"""The M1 contract with OpenBot, through the real HTTP path (spec §6, §9 "Adapter contract").

Each test sends a run shaped like what OpenBot sends (docs/agent-frameworks.md, "What your agent
is sent") and checks what reaches the model and what streams back.
"""

import httpx

from tests.conftest import BOT_KEY
from tests.support.agui import event_types, load_run_input, post_run
from tests.support.scripted_model import ScriptedModel
from triage_crew.bots.echo import INSTRUCTIONS

FIRST_TURN = "openbot_first_turn.json"


def all_text(model: ScriptedModel) -> str:
    call = model.calls[-1]
    parts = [str(getattr(p, "content", "")) for m in call.messages for p in m.parts]
    instructions = getattr(call.messages[-1], "instructions", "") or ""
    return "\n".join([*parts, instructions])


async def test_openbot_role_reaches_the_model_as_a_system_prompt(
    client: httpx.AsyncClient, model: ScriptedModel
) -> None:
    r, events = await post_run(client, "/echo", load_run_input(FIRST_TURN, "hi"), BOT_KEY)
    assert r.status_code == 200
    assert event_types(events)[0] == "RUN_STARTED"
    assert event_types(events)[-1] == "RUN_FINISHED"
    first_request = model.calls[-1].messages[0]
    system_parts = [p for p in first_request.parts if p.part_kind == "system-prompt"]
    assert any("ROLE-MARKER-7" in p.content for p in system_parts)


async def test_echo_instructions_reach_the_model(
    client: httpx.AsyncClient, model: ScriptedModel
) -> None:
    await post_run(client, "/echo", load_run_input(FIRST_TURN, "hi"), BOT_KEY)
    assert INSTRUCTIONS.splitlines()[0] in all_text(model)


async def test_the_whole_conversation_reaches_the_model(
    client: httpx.AsyncClient, model: ScriptedModel
) -> None:
    # Answers from other Bots arrive as `bot-answer:` user rows, and OpenBot's working rules as a
    # user message of their own. Both must reach the model (ADR 0002).
    await post_run(client, "/echo", load_run_input(FIRST_TURN, "what can you see?"), BOT_KEY)
    text = all_text(model)
    for marker in ("RULES-MARKER-3", "ANSWER-MARKER-5", "what can you see?", "<your_tools>"):
        assert marker in text


async def test_the_reply_streams_back_as_text(client: httpx.AsyncClient) -> None:
    _, events = await post_run(client, "/echo", load_run_input(FIRST_TURN, "hi"), BOT_KEY)
    text = "".join(e.get("delta", "") for e in events if e["type"] == "TEXT_MESSAGE_CONTENT")
    assert text == "Echo here."


async def test_openbot_tools_are_offered_to_the_model(
    client: httpx.AsyncClient, model: ScriptedModel
) -> None:
    await post_run(client, "/echo", load_run_input(FIRST_TURN, "hi"), BOT_KEY)
    assert "computer_run_command" in model.calls[-1].tool_names
    assert "server_info" in model.calls[-1].tool_names


async def test_an_openbot_tool_call_ends_the_run_for_openbot_to_execute(
    client: httpx.AsyncClient, model: ScriptedModel
) -> None:
    _, events = await post_run(client, "/echo", load_run_input(FIRST_TURN, "run uname"), BOT_KEY)
    types = event_types(events)
    assert "TOOL_CALL_START" in types
    assert "TOOL_CALL_END" in types
    assert "TOOL_CALL_RESULT" not in types  # OpenBot runs it through its policy gateway, not us
    assert types[-1] == "RUN_FINISHED"
    start = next(e for e in events if e["type"] == "TOOL_CALL_START")
    assert start["toolCallName"] == "computer_run_command"
    assert len(model.calls) == 1


async def test_the_next_run_carries_openbots_tool_result(
    client: httpx.AsyncClient, model: ScriptedModel
) -> None:
    body = load_run_input(FIRST_TURN, "run uname")
    body["runId"] = "run-0002"
    body["messages"] += [
        {
            "id": "assistant-0001",
            "role": "assistant",
            "content": "",
            "toolCalls": [
                {
                    "id": "call-1",
                    "type": "function",
                    "function": {
                        "name": "computer_run_command",
                        "arguments": '{"command": "uname -a"}',
                    },
                }
            ],
        },
        {
            "id": "tool-0001",
            "role": "tool",
            "toolCallId": "call-1",
            "content": "Linux bot-computer 6.8",
        },
    ]
    _, events = await post_run(client, "/echo", body, BOT_KEY)
    assert model.calls[-1].has_tool_return()
    text = "".join(e.get("delta", "") for e in events if e["type"] == "TEXT_MESSAGE_CONTENT")
    assert text == "Echo here. Got the tool result."


async def test_a_server_tool_runs_in_process_and_returns_its_result(
    client: httpx.AsyncClient, model: ScriptedModel
) -> None:
    _, events = await post_run(client, "/echo", load_run_input(FIRST_TURN, "server info"), BOT_KEY)
    results = [e for e in events if e["type"] == "TOOL_CALL_RESULT"]
    assert len(results) == 1
    assert '"service":"triage-crew"' in results[0]["content"].replace(" ", "")
    assert len(model.calls) == 2  # the call, then the model reads the result and answers
