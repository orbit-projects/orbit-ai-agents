# Orbit AI Agents

Agent interfaces and tool-use infrastructure for Orbit AI applications.

## Scope

Define agent inputs and outputs, tool registration and authorization hooks, context and memory contracts, and integration points for external runtimes including GabbyAI.

## Architecture

See [the architecture guide](docs/architecture.md) for ownership, contracts, security boundaries, and planned integration points. This package follows Orbit's plugin-first design: contracts stay provider-neutral, optional implementations remain replaceable, and provider credentials are never embedded in source or examples.

## Status

This repository is in pre-alpha development. The initial implementation defines bounded agent-turn and memory protocols plus a typed tool registry and dispatcher. Tool arguments are size-bounded, authorized through `orbit-ai-security`, and validated by strict Pydantic models before an async handler runs. With no policy configured, dispatch denies every call. No model client, persistent memory backend, or autonomous loop is bundled.

## Installation

The package is published independently and targets Python 3.11 through 3.14. Installation instructions will be finalized with the first published pre-release. Until then, use an editable checkout in a local Orbit workspace.

## Development

Read [CONTRIBUTING.md](CONTRIBUTING.md) before making changes. Use deterministic local tests by default. Provider calls, model downloads, paid APIs, and external services must remain opt-in.

## Security and license

Report vulnerabilities using [SECURITY.md](SECURITY.md). This project is licensed under Apache-2.0; see [LICENSE](LICENSE).
