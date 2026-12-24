# Orbit AI Agents

Agent interfaces and tool-use infrastructure for Orbit AI applications.

## Scope

Define agent inputs and outputs, tool registration and authorization hooks, context and memory contracts, and integration points for external runtimes including GabbyAI.

## Architecture

See [the architecture guide](docs/architecture.md) for ownership, contracts, security boundaries, and planned integration points. This package follows Orbit's plugin-first design: contracts stay provider-neutral, optional implementations remain replaceable, and provider credentials are never embedded in source or examples.

## Status

This repository is in pre-alpha development. The initial implementation defines bounded agent-turn and memory protocols plus a typed tool registry and dispatcher. Tool arguments are size-bounded, authorized through `orbit-ai-security`, and validated by strict Pydantic models before an async handler runs. With no policy configured, dispatch denies every call. No model client, persistent memory backend, or autonomous loop is bundled.

## Installation

The package has not been published and targets Python 3.11 through 3.14. From an Orbit workspace
root, install the local contracts and development package with:

```bash
python -m pip install -e ./orbit-ai -e ./orbit-ai-security -e './orbit-ai-agents[dev]'
```

## Local authorized tool dispatch

The package provides tool registration and dispatch, not a model client or autonomous loop. This
example registers one strict local handler and allows only one actor/tool pair:

```python
import asyncio

from orbit_ai import AIToolCall
from orbit_ai_agents import ToolDispatcher, ToolInput, ToolRegistry
from orbit_ai_security import AllowListToolAuthorizer, ToolGrant
from pydantic import Field


class LookupInput(ToolInput):
    order_id: str = Field(min_length=1, max_length=64)


async def lookup_order(arguments: LookupInput) -> object:
    return {"status": "found", "order_id": arguments.order_id}


async def main() -> None:
    registry = ToolRegistry()
    registry.register(
        name="lookup_order",
        description="Read one order by identifier.",
        input_model=LookupInput,
        handler=lookup_order,
    )
    authorizer = AllowListToolAuthorizer(
        [ToolGrant(actor_id="operator-1", tool_name="lookup_order")],
        policy_id="local-example",
    )
    dispatcher = ToolDispatcher(registry, authorizer=authorizer)
    result = await dispatcher.dispatch(
        AIToolCall(call_id="call-1", name="lookup_order", arguments={"order_id": "order-123"}),
        actor_id="operator-1",
        session_id="session-1",
    )
    print(result.output_json)


asyncio.run(main())
```

An omitted authorizer denies all dispatches. This example exercises only the local dispatcher; it
does not connect a model, persist memory, or implement an autonomous agent loop.

## Development

Read [CONTRIBUTING.md](CONTRIBUTING.md) before making changes. The [development and release
guide](docs/development.md) lists quality gates and dispatch security requirements. Use deterministic
local tests by default. Provider calls, model downloads, paid APIs, and external services must
remain opt-in.

## Security and license

Report vulnerabilities using [SECURITY.md](SECURITY.md). This project is licensed under Apache-2.0; see [LICENSE](LICENSE).
