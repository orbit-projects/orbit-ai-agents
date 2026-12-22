# Architecture

## Purpose and ownership

Define agent inputs and outputs, tool registration and authorization hooks, context and memory contracts, and integration points for external runtimes including GabbyAI.

This repository owns the named boundary above. It depends on `orbit-ai` for shared AI contracts when needed and must not copy those contracts into a private parallel namespace. Provider-specific behavior, credentials, transport details, and vendor error translation belong in provider adapters.

The initial implementation includes `AgentContext`, `AgentRunResult`, `Agent`, and `AgentMemory`
contracts, plus `ToolInput`, `ToolRegistry`, and `ToolDispatcher`. A tool's input model must derive
from `ToolInput`, which is strict and forbids extra fields. Dispatch checks argument size, asks the
`orbit-ai-security` policy, validates arguments, invokes the async handler, and bounds the JSON
result. If no policy is supplied, `DenyAllToolAuthorizer` blocks execution. `REQUIRE_REVIEW` also
blocks execution; the application owns the human approval flow.

The package does not provide an autonomous model/tool loop, durable memory, provider client, or
application identity system. Those choices remain explicit application composition. Tool output
is untrusted data and must be filtered or redacted before it is sent to a model or exposed to a
user.

## Contract principles

- Use typed, validated Pydantic v2 models at public data boundaries where validation is required.
- Make ownership, cancellation, retries, timeouts, resource cleanup, and error redaction explicit.
- Keep network services and provider SDKs out of deterministic unit tests.
- Use capability interfaces and small adapters so applications can replace providers.
- Version public contracts deliberately and document compatibility changes.

## Security boundary

Treat prompts, documents, model output, tool results, and provider errors as untrusted input. Do not log secrets, raw credentials, or sensitive prompt and response content by default. Any operation that can invoke tools, spend provider credits, or transmit user data must be explicit and bounded.

## Integration

Applications compose this package with Orbit's existing vector, search, secret, tracing, metrics, and runtime packages where relevant. Dependencies remain optional unless this package cannot fulfill its documented contract without them. Cross-repository integration tests must use local fakes by default; live tests require an explicit marker and documented credentials.
