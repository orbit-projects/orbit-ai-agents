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
"""Typed tool registration and authorized dispatch for AI agents."""

from __future__ import annotations

import json
from collections.abc import Awaitable, Callable
from typing import Any, TypeVar

from orbit_ai import AIToolCall, AIToolDefinition
from orbit_ai_security import (
    DenyAllToolAuthorizer,
    SecurityDecision,
    SecurityEffect,
    ToolAuthorizationRequest,
    ToolAuthorizer,
    TrustBoundary,
)
from pydantic import BaseModel, ConfigDict, Field, JsonValue, TypeAdapter, ValidationError


class ToolInput(BaseModel):
    """Strict base class for Pydantic tool argument models."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class ToolCallResult(BaseModel):
    """JSON text to return to the model after an authorized tool call."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    call_id: str = Field(min_length=1, max_length=256)
    tool_name: str = Field(min_length=1, max_length=64)
    output_json: str = Field(min_length=1, max_length=4_194_304, repr=False)


class ToolDispatchError(Exception):
    """Safe tool dispatch failure with an optional authorization decision."""

    def __init__(self, message: str, *, decision: SecurityDecision | None = None) -> None:
        """Create a bounded error without retaining arguments or handler exception details."""
        self.decision = decision
        super().__init__(message)


_InputT = TypeVar("_InputT", bound=ToolInput)


class ToolRegistry:
    """Register typed application tools and expose their JSON schemas to a model."""

    def __init__(self) -> None:
        """Create an empty registry; registrations are application-owned."""
        self._tools: dict[
            str,
            tuple[AIToolDefinition, type[ToolInput], Callable[[Any], Awaitable[object]]],
        ] = {}

    def register(
        self,
        *,
        name: str,
        description: str,
        input_model: type[_InputT],
        handler: Callable[[_InputT], Awaitable[object]],
    ) -> AIToolDefinition:
        """Register one strict Pydantic input model and its asynchronous implementation."""
        if not issubclass(input_model, ToolInput):
            raise TypeError("tool input models must inherit from ToolInput")
        if (
            input_model.model_config.get("extra") != "forbid"
            or input_model.model_config.get("strict") is not True
        ):
            raise ValueError("tool input models must use strict validation and forbid extra fields")
        if name in self._tools:
            raise ValueError("a tool with this name is already registered")
        try:
            definition = AIToolDefinition(
                name=name,
                description=description,
                input_schema=input_model.model_json_schema(),
            )
        except ValidationError as exc:
            raise ValueError("the tool definition is invalid") from exc
        self._tools[name] = (definition, input_model, handler)
        return definition

    def definitions(self) -> tuple[AIToolDefinition, ...]:
        """Return provider-neutral schemas in registration order."""
        return tuple(definition for definition, _, _ in self._tools.values())

    def _get(self, name: str) -> tuple[type[ToolInput], Callable[[Any], Awaitable[object]]]:
        try:
            _, input_model, handler = self._tools[name]
            return input_model, handler
        except KeyError:
            raise ToolDispatchError("The requested tool is not registered.") from None


class ToolDispatcher:
    """Authorize, validate, and invoke one model-requested tool with bounded JSON."""

    def __init__(
        self,
        registry: ToolRegistry,
        *,
        authorizer: ToolAuthorizer | None = None,
        max_input_bytes: int = 65_536,
        max_output_bytes: int = 262_144,
    ) -> None:
        """Bind a registry and policy; calls are denied when no authorizer is supplied."""
        if not 1 <= max_input_bytes <= 1_048_576:
            raise ValueError("max_input_bytes must be between 1 and 1048576")
        if not 1 <= max_output_bytes <= 4_194_304:
            raise ValueError("max_output_bytes must be between 1 and 4194304")
        self._registry = registry
        self._authorizer = DenyAllToolAuthorizer() if authorizer is None else authorizer
        self._max_input_bytes = max_input_bytes
        self._max_output_bytes = max_output_bytes

    async def dispatch(
        self,
        call: AIToolCall,
        *,
        actor_id: str,
        session_id: str,
        source: TrustBoundary = TrustBoundary.PROVIDER_OUTPUT,
    ) -> ToolCallResult:
        """Run a registered tool only after authorization and strict Pydantic validation."""
        input_model, handler = self._registry._get(call.name)
        try:
            arguments_json = json.dumps(call.arguments, separators=(",", ":"), allow_nan=False)
        except (TypeError, ValueError, RecursionError):
            raise ToolDispatchError("The model returned invalid tool arguments.") from None
        if len(arguments_json.encode("utf-8")) > self._max_input_bytes:
            raise ToolDispatchError("The model returned tool arguments that exceed the size limit.")

        try:
            decision = await self._authorizer.authorize(
                ToolAuthorizationRequest(
                    actor_id=actor_id,
                    tool_name=call.name,
                    session_id=session_id,
                    source=source,
                    arguments=call.arguments,
                )
            )
        except Exception:
            raise ToolDispatchError("The tool authorization policy could not decide.") from None
        if decision.effect is not SecurityEffect.ALLOW:
            raise ToolDispatchError(
                "The tool action was not authorized for execution.", decision=decision
            )

        try:
            arguments = input_model.model_validate(call.arguments, strict=True)
        except ValidationError:
            raise ToolDispatchError(
                "The model returned tool arguments that failed validation."
            ) from None

        try:
            output = await handler(arguments)
            output_json = json.dumps(output, separators=(",", ":"), allow_nan=False)
        except Exception:
            raise ToolDispatchError("The tool failed while processing the request.") from None
        if len(output_json.encode("utf-8")) > self._max_output_bytes:
            raise ToolDispatchError("The tool result exceeded the output size limit.")
        try:
            TypeAdapter(JsonValue).validate_json(output_json, strict=True)
        except ValidationError:
            raise ToolDispatchError("The tool returned a value that is not valid JSON.") from None
        return ToolCallResult(call_id=call.call_id, tool_name=call.name, output_json=output_json)
