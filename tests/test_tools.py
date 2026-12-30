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
"""Tests for typed and authorized tool dispatch."""

from __future__ import annotations

import asyncio

import pytest
from orbit_ai import AIToolCall
from orbit_ai_security import (
    AllowListToolAuthorizer,
    SecurityDecision,
    ToolAuthorizationRequest,
    ToolGrant,
)
from pydantic import Field

from orbit_ai_agents import ToolDispatcher, ToolDispatchError, ToolInput, ToolRegistry


class LookupInput(ToolInput):
    """Strict arguments for reading an order by identifier."""

    order_id: str = Field(min_length=1, max_length=64)


def _call(**arguments: object) -> AIToolCall:
    return AIToolCall(call_id="call-1", name="lookup_order", arguments=arguments)


def test_dispatch_requires_explicit_authorization_and_validates_arguments() -> None:
    calls: list[str] = []

    async def lookup(arguments: LookupInput) -> object:
        calls.append(arguments.order_id)
        return {"status": "found", "order_id": arguments.order_id}

    registry = ToolRegistry()
    definition = registry.register(
        name="lookup_order",
        description="Read one order.",
        input_model=LookupInput,
        handler=lookup,
    )
    authorizer = AllowListToolAuthorizer(
        [ToolGrant(actor_id="operator-1", tool_name="lookup_order")],
        policy_id="ops-v1",
    )
    dispatcher = ToolDispatcher(registry, authorizer=authorizer)
    result = asyncio.run(
        dispatcher.dispatch(
            _call(order_id="order-123"),
            actor_id="operator-1",
            session_id="session-1",
        )
    )

    assert calls == ["order-123"]
    assert result.call_id == "call-1"
    assert result.tool_name == definition.name
    assert result.output_json == '{"status":"found","order_id":"order-123"}'
    assert registry.definitions() == (definition,)


def test_unconfigured_authorizer_denies_without_running_tool() -> None:
    calls: list[str] = []

    async def lookup(arguments: LookupInput) -> object:
        calls.append(arguments.order_id)
        return {"status": "found"}

    registry = ToolRegistry()
    registry.register(
        name="lookup_order",
        description="Read one order.",
        input_model=LookupInput,
        handler=lookup,
    )
    dispatcher = ToolDispatcher(registry)

    with pytest.raises(ToolDispatchError, match="not authorized") as error:
        asyncio.run(
            dispatcher.dispatch(
                _call(order_id="order-123"),
                actor_id="operator-1",
                session_id="session-1",
            )
        )

    assert calls == []
    assert error.value.decision is not None
    assert error.value.decision.effect.value == "deny"


def test_invalid_arguments_and_review_decisions_do_not_execute_tool() -> None:
    calls: list[str] = []

    async def lookup(arguments: LookupInput) -> object:
        calls.append(arguments.order_id)
        return {"status": "found"}

    registry = ToolRegistry()
    registry.register(
        name="lookup_order",
        description="Read one order.",
        input_model=LookupInput,
        handler=lookup,
    )
    authorizer = AllowListToolAuthorizer(
        [ToolGrant(actor_id="*", tool_name="lookup_order", requires_review=True)],
        policy_id="ops-review",
    )
    dispatcher = ToolDispatcher(registry, authorizer=authorizer)

    with pytest.raises(ToolDispatchError, match="not authorized"):
        asyncio.run(
            dispatcher.dispatch(
                _call(order_id="order-123"),
                actor_id="operator-1",
                session_id="session-1",
            )
        )
    assert calls == []

    allow = AllowListToolAuthorizer(
        [ToolGrant(actor_id="operator-1", tool_name="lookup_order")],
        policy_id="ops-v1",
    )
    validated_dispatcher = ToolDispatcher(registry, authorizer=allow)
    with pytest.raises(ToolDispatchError, match="failed validation"):
        asyncio.run(
            validated_dispatcher.dispatch(
                _call(order_id="order-123", unexpected="value"),
                actor_id="operator-1",
                session_id="session-1",
            )
        )
    assert calls == []


def test_input_size_is_bounded_before_authorization() -> None:
    authorizer_calls: list[bool] = []

    class RecordingAuthorizer:
        async def authorize(self, request: ToolAuthorizationRequest) -> SecurityDecision:
            del request
            authorizer_calls.append(True)
            raise AssertionError("oversized input should be rejected before policy invocation")

    async def lookup(arguments: LookupInput) -> object:
        return {"status": "found"}

    registry = ToolRegistry()
    registry.register(
        name="lookup_order",
        description="Read one order.",
        input_model=LookupInput,
        handler=lookup,
    )
    dispatcher = ToolDispatcher(registry, authorizer=RecordingAuthorizer(), max_input_bytes=8)

    with pytest.raises(ToolDispatchError, match="size limit"):
        asyncio.run(
            dispatcher.dispatch(
                _call(order_id="this-identifier-is-too-large"),
                actor_id="operator-1",
                session_id="session-1",
            )
        )
    assert authorizer_calls == []


def test_dispatch_accepts_configured_output_above_default_result_limit() -> None:
    class EmptyInput(ToolInput):
        pass

    async def respond(arguments: EmptyInput) -> object:
        del arguments
        return "x" * 262_145

    registry = ToolRegistry()
    registry.register(
        name="large_result",
        description="Return a bounded text result.",
        input_model=EmptyInput,
        handler=respond,
    )
    authorizer = AllowListToolAuthorizer(
        [ToolGrant(actor_id="operator-1", tool_name="large_result")],
        policy_id="large-result-v1",
    )
    dispatcher = ToolDispatcher(registry, authorizer=authorizer, max_output_bytes=300_000)

    result = asyncio.run(
        dispatcher.dispatch(
            AIToolCall(call_id="call-1", name="large_result", arguments={}),
            actor_id="operator-1",
            session_id="session-1",
        )
    )

    assert len(result.output_json) == 262_147
