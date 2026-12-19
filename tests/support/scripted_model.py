"""A fake model for offline tests: records what the agent sends and answers by a script.

Built on Pydantic AI's `FunctionModel`, so the real agent loop, tool schema building and AG-UI
event stream all run; only the network call to a provider is replaced.
"""

from __future__ import annotations

import json
from collections.abc import AsyncIterator, Callable
from dataclasses import dataclass, field

from pydantic_ai.messages import ModelMessage, ModelRequest, ToolReturnPart
from pydantic_ai.models.function import AgentInfo, DeltaToolCall, DeltaToolCalls, FunctionModel


@dataclass
class Reply:
    """One model turn: text, or a single tool call."""

    text: str | None = None
    tool: str | None = None
    args: dict[str, object] = field(default_factory=dict)


Script = Callable[[list[ModelMessage], AgentInfo], Reply]


@dataclass
class Call:
    messages: list[ModelMessage]
    info: AgentInfo

    @property
    def tool_names(self) -> list[str]:
        return [t.name for t in self.info.function_tools]

    @property
    def last_request(self) -> ModelRequest:
        last = self.messages[-1]
        assert isinstance(last, ModelRequest)
        return last

    def has_tool_return(self) -> bool:
        return any(isinstance(p, ToolReturnPart) for p in self.last_request.parts)


class ScriptedModel:
    def __init__(self, script: Script) -> None:
        self.script = script
        self.calls: list[Call] = []
        self.model = FunctionModel(stream_function=self._stream, model_name="scripted")

    async def _stream(
        self, messages: list[ModelMessage], info: AgentInfo
    ) -> AsyncIterator[str | DeltaToolCalls]:
        self.calls.append(Call(list(messages), info))
        reply = self.script(messages, info)
        if reply.tool is not None:
            yield {
                0: DeltaToolCall(
                    name=reply.tool, json_args=json.dumps(reply.args), tool_call_id="call-1"
                )
            }
        else:
            yield reply.text or ""


def latest_user_text(messages: list[ModelMessage]) -> str:
    last = messages[-1]
    assert isinstance(last, ModelRequest)
    return " ".join(str(getattr(p, "content", "")) for p in last.parts)
