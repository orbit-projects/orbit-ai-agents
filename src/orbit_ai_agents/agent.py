# Copyright 2026-present Orbit Contributors.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Agent execution and memory protocols without a bundled general-purpose runtime."""

from __future__ import annotations

from collections.abc import Sequence
from enum import StrEnum
from typing import Annotated, Protocol, runtime_checkable

from pydantic import BaseModel, ConfigDict, Field

from orbit_ai import AIMessage, AIToolDefinition


class AgentContext(BaseModel):
    """One bounded agent turn with application identity and declared tool surface."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    actor_id: Annotated[str, Field(min_length=1, max_length=256)]
    session_id: Annotated[str, Field(min_length=1, max_length=256)]
    messages: Annotated[tuple[AIMessage, ...], Field(min_length=1, max_length=512)]
    tools: Annotated[tuple[AIToolDefinition, ...], Field(max_length=128)] = ()
    max_tool_calls: Annotated[int, Field(ge=0, le=64)] = 8


class AgentOutcome(StrEnum):
    """Normalized end state for one agent turn."""

    COMPLETE = "complete"
    NEEDS_INPUT = "needs_input"
    REVIEW_REQUIRED = "review_required"
    TOOL_LIMIT_REACHED = "tool_limit_reached"


class AgentRunResult(BaseModel):
    """Bounded messages and outcome returned by an implementation-owned agent loop."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    outcome: AgentOutcome
    messages: Annotated[tuple[AIMessage, ...], Field(min_length=1, max_length=1024)]
    tool_calls_used: Annotated[int, Field(ge=0, le=64)]


@runtime_checkable
class Agent(Protocol):
    """One application-selected agent composition; this interface owns no execution policy."""

    async def run(self, context: AgentContext) -> AgentRunResult:
        """Run one turn while respecting cancellation, budgets, and tool authorization."""


@runtime_checkable
class AgentMemory(Protocol):
    """Optional application-owned session memory interface with explicit writes."""

    async def load(self, session_id: str, *, limit: int) -> Sequence[AIMessage]:
        """Load a bounded recent history for one session."""

    async def append(self, session_id: str, messages: Sequence[AIMessage]) -> None:
        """Persist explicitly selected messages according to application retention policy."""
