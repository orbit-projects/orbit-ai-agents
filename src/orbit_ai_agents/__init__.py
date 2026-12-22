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
"""Agent interfaces and tool-use infrastructure for Orbit AI applications."""

from orbit_ai_agents.agent import Agent, AgentContext, AgentMemory, AgentOutcome, AgentRunResult
from orbit_ai_agents.tools import (
    ToolCallResult,
    ToolDispatcher,
    ToolDispatchError,
    ToolInput,
    ToolRegistry,
)

__version__ = "0.1.0a1"

__all__ = [
    "Agent",
    "AgentContext",
    "AgentMemory",
    "AgentOutcome",
    "AgentRunResult",
    "ToolCallResult",
    "ToolDispatchError",
    "ToolDispatcher",
    "ToolInput",
    "ToolRegistry",
    "__version__",
]
